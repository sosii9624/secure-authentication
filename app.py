

from flask import Flask, render_template, redirect, url_for, request, flash, session
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user
from flask_bcrypt import Bcrypt
import random
import re
import smtplib
from email.mime.text import MIMEText
import os
import time
from dotenv import load_dotenv

# ================= LOAD ENV =================
load_dotenv()

app = Flask(__name__)

# ================= CONFIG =================
app.config['SECRET_KEY'] = os.getenv("SECRET_KEY", "fallback_secret")
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.config['SESSION_COOKIE_SECURE'] = False  # True when using HTTPS

db = SQLAlchemy(app)
bcrypt = Bcrypt(app)

login_manager = LoginManager(app)
login_manager.login_view = 'login'

# ================= EMAIL CONFIG =================
SMTP_EMAIL = os.getenv("EMAIL_USER")
SMTP_PASSWORD = os.getenv("EMAIL_PASS")


def send_email(receiver_email, subject, message):
    if not SMTP_EMAIL or not SMTP_PASSWORD:
        print("❌ Email config missing")
        return False

    msg = MIMEText(message)
    msg["Subject"] = subject
    msg["From"] = SMTP_EMAIL
    msg["To"] = receiver_email

    # Try TLS
    try:
        server = smtplib.SMTP("smtp.gmail.com", 587, timeout=10)
        server.starttls()
        server.login(SMTP_EMAIL, SMTP_PASSWORD)
        server.sendmail(SMTP_EMAIL, receiver_email, msg.as_string())
        server.quit()
        return True
    except Exception as e:
        print("❌ Email error:", e)

    # Fallback SSL
    try:
        server = smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=10)
        server.login(SMTP_EMAIL, SMTP_PASSWORD)
        server.sendmail(SMTP_EMAIL, receiver_email, msg.as_string())
        server.quit()
        return True
    except Exception as e:
        print("❌ SSL Email failed:", e)

    return False


# ================= PASSWORD CHECK =================
def is_strong_password(password):
    if len(password) < 8:
        return False, "Password must be at least 8 characters"
    if not re.search(r"[A-Z]", password):
        return False, "Must include uppercase letter"
    if not re.search(r"[a-z]", password):
        return False, "Must include lowercase letter"
    if not re.search(r"[0-9]", password):
        return False, "Must include number"
    return True, "Strong password"


# ================= USER MODEL =================
class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    is_verified = db.Column(db.Boolean, default=False)


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


# ================= REGISTER =================
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':

        username = request.form['username']
        email = request.form['email']
        password = request.form['password']

        valid, msg = is_strong_password(password)
        if not valid:
            flash(msg, "error")
            return redirect(url_for('register'))

        if User.query.filter_by(username=username).first():
            flash("Username exists", "error")
            return redirect(url_for('register'))

        if User.query.filter_by(email=email).first():
            flash("Email already used", "error")
            return redirect(url_for('register'))

        hashed = bcrypt.generate_password_hash(password).decode('utf-8')

        user = User(username=username, email=email, password=hashed)
        db.session.add(user)
        db.session.commit()

        code = str(random.randint(1000, 9999))
        session['verify_code'] = code
        session['verify_exp'] = time.time() + 300
        session['email'] = email

        if not send_email(email, "Verify Account", f"Your code: {code}"):
            flash("Email failed. Check console for code.", "error")
            print("🔐 VERIFY CODE:", code)

        return redirect(url_for('verify'))

    return render_template('register.html')


# ================= VERIFY =================
@app.route('/verify', methods=['GET', 'POST'])
def verify():
    if request.method == 'POST':

        if time.time() > session.get('verify_exp', 0):
            flash("Code expired", "error")
            return redirect(url_for('register'))

        if request.form.get('code') == session.get('verify_code'):

            user = User.query.filter_by(email=session.get('email')).first()
            if user:
                user.is_verified = True
                db.session.commit()

            session.clear()
            flash("Account verified", "success")
            return redirect(url_for('login'))

        flash("Invalid code", "error")

    return render_template('verify.html')


# ================= LOGIN =================
@app.route('/', methods=['GET', 'POST'])
@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        user = User.query.filter_by(username=request.form['username']).first()

        if user and bcrypt.check_password_hash(user.password, request.form['password']):

            if not user.is_verified:
                flash("Please verify first", "info")
                return redirect(url_for('verify'))

            otp = str(random.randint(100000, 999999))
            session['otp'] = otp
            session['otp_exp'] = time.time() + 300
            session['user_id'] = user.id

            if not send_email(user.email, "Login OTP", f"Your OTP: {otp}"):
                flash("Email failed. Check console for OTP.", "error")
                print("🔐 LOGIN OTP:", otp)

            return redirect(url_for('otp'))

        flash("Invalid login", "error")

    return render_template('login.html')


# ================= OTP =================
@app.route('/otp', methods=['GET', 'POST'])
def otp():

    if request.method == 'POST':

        if time.time() > session.get('otp_exp', 0):
            flash("OTP expired", "error")
            return redirect(url_for('login'))

        if request.form.get('otp') == session.get('otp'):

            user = db.session.get(User, session.get('user_id'))
            login_user(user)

            session.clear()
            flash("Login success", "success")
            return redirect(url_for('dashboard'))

        flash("Invalid OTP", "error")

    return render_template('otp.html')


# ================= FORGOT PASSWORD =================
@app.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():

    if request.method == 'POST':

        email = request.form['email']
        user = User.query.filter_by(email=email).first()

        if not user:
            flash("Email not found", "error")
            return redirect(url_for('forgot_password'))

        otp = str(random.randint(100000, 999999))
        session['reset_otp'] = otp
        session['reset_exp'] = time.time() + 300
        session['reset_email'] = email

        if not send_email(email, "Reset OTP", f"Your OTP: {otp}"):
            flash("Email failed. Check console for OTP.", "error")
            print("🔐 RESET OTP:", otp)

        return redirect(url_for('reset_verify'))

    return render_template('forgot_password.html')


# ================= RESET VERIFY =================
@app.route('/reset-verify', methods=['GET', 'POST'])
def reset_verify():

    if request.method == 'POST':

        if time.time() > session.get('reset_exp', 0):
            flash("OTP expired", "error")
            return redirect(url_for('forgot_password'))

        if request.form.get('otp') == session.get('reset_otp'):
            flash("OTP verified", "success")
            return redirect(url_for('reset_password'))

        flash("Invalid OTP", "error")

    return render_template('reset_verify.html')


# ================= RESET PASSWORD =================
@app.route('/reset-password', methods=['GET', 'POST'])
def reset_password():

    if request.method == 'POST':

        new_password = request.form['password']

        valid, msg = is_strong_password(new_password)
        if not valid:
            flash(msg, "error")
            return redirect(url_for('reset_password'))

        email = session.get('reset_email')
        user = User.query.filter_by(email=email).first()

        if user:
            user.password = bcrypt.generate_password_hash(new_password).decode('utf-8')
            db.session.commit()

            session.clear()

            flash("Password reset successful", "success")
            return redirect(url_for('login'))

        flash("User not found", "error")

    return render_template('reset_password.html')


# ================= DASHBOARD =================
@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html')


# ================= LOGOUT =================
@app.route('/logout')
@login_required
def logout():
    logout_user()
    session.clear()
    return redirect(url_for('login'))


# ================= RUN =================
if __name__ == "__main__":
    with app.app_context():
        db.create_all()

        app.run(host='0.0.0.0', port=5000, debug=False)