# 🔐 Secure Authentication System (Flask)

A simple and secure authentication system built using Flask.  
This project includes user registration, login, password hashing, and email-based OTP verification.

---

## 🚀 Features

- User Registration  
- User Login & Logout  
- Password Hashing (Flask-Bcrypt)  
- Email OTP Verification  
- Session Management  
- Input Validation  
- Flash Messages for feedback  

---

## 🛠️ Technologies Used

- Python  
- Flask  
- Flask-Login  
- Flask-SQLAlchemy  
- Flask-Bcrypt  
- HTML / CSS  
- SMTP Email (Gmail)

---

## 📂 Project Structure

secure-authentication/
│
├── app.py  
├── requirements.txt  
├── README.md  
├── .gitignore  
├── .env  
│
├── templates/  
│   ├── login.html  
│   ├── register.html  
│   ├── dashboard.html  
│
├── static/  
│   └── style.css  
│
└── instance/  

---

## ⚙️ Installation & Setup

### 1. Clone the repository
git clone https://github.com/sosii9624/secure-authentication.git  
cd secure-authentication  

---

### 2. Create virtual environment
python -m venv venv  

---

### 3. Activate virtual environment

Windows:
venv\Scripts\activate  

Mac/Linux:
source venv/bin/activate  

---

### 4. Install dependencies
pip install -r requirements.txt  

---

## ▶️ Run the Application
python app.py  

Open in browser:
http://127.0.0.1:5000/

---

## 🔐 Environment Variables

Create a `.env` file and add:

EMAIL_USER=your-email@gmail.com  
EMAIL_PASS=your-gmail-app-password  
SECRET_KEY=your-secret-key  

---

## ⚠️ Important Notes

- Never upload `.env` file to GitHub  
- Use Gmail App Password (not real password)  
- Enable SMTP for email sending  

---

## 📦 requirements.txt

Flask  
Flask-Login  
Flask-SQLAlchemy  
Flask-Bcrypt  
python-dotenv  

---

## 🧠 How It Works

User registers → password is hashed → OTP sent to email → user verifies OTP → login allowed → session starts securely.

---

## 👨‍💻 Author

Sosina Amare  

---

## 📜 License

This project is for educational purposes only.
