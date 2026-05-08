# AI-Powered Cyber Defense System

Ek advanced Security Command Center jo AI (Machine Learning) ka use karke real-time mein attacks (SQL Injection, XSS) ko detect karta hai, hackers ko Honeypot mein phasata hai, aur admin ko instant email alerts bhejta hai.

## Key Features

* **AI Attack Detection:** Machine Learning model ka use karke malicious payloads ko identify karta hai.
* **Dynamic Honeypot:** Hacker ko asli system se door ek fake terminal environment mein redirect kar deta hai.
* **Automatic IP Blacklisting:** Attack detect hote hi hacker ki IP block ho jati hai taaki wo dobara access na kar sake.
* **Smart Admin Dashboard:** Real-time stats, attack frequency graphs, aur user activity logs.
* **Email Alerts:** Instant notifications `SMTP` ke zariye admin ke mailbox mein.
* **Whitelisting:** Localhost (`127.0.0.1`) ko special protection di gayi hai taaki admin testing ke waqt block na ho.
* **Forensic Reports:** Saare attack logs ko CSV format mein download karne ki suvidha.

## 🛠Tech Stack

* **Backend:** Python (Flask)
* **AI/ML:** Scikit-learn (Random Forest/SVM), Pickle, Vectorizer
* **Database:** SQLite3
* **Frontend:** HTML5, CSS3 (Bootstrap 5), JavaScript (Chart.js)
* **Security:** Flask-Limiter (Rate Limiting), Manual IP Blacklisting

## Installation & Setup

1. **Python Install Karein:**
Ensure karein ki aapke system mein Python 3.x installed hai.
2. **Dependencies Install Karein:**
```bash
pip install flask flask-limiter scikit-learn

```


3. **Files Structure Check Karein:**
* `app.py` (Main Server)
* `templates/` (index, dashboard, honeypot, blocked)
* `static/js/dashboard.js`
* `cyber_ai_model.pkl` & `vectorizer.pkl` (AI Models)


4. **Run Karein:**
```bash
python app.py

```



## How to Test (The Demo Flow)

### 1. Admin Access

* Browser mein `http://127.0.0.1:5000` open karein.
* Aap localhost par hain, isliye aap koi bhi payload daalenge toh block nahi honge aur seedha **Dashboard** par pahunchenge.

### 2. Hacker Attack (Real Demo)

* Apne mobile se laptop ki IP (`192.168.31.46:5000`) par jayein.
* Login mein malicious code daalein: `' OR 1=1 --`.
* **System Action:** Mobile par **Honeypot** dikhega, Laptop Dashboard par **Red Alert** aayega, aur **Email** trigger ho jayega.

## Database Schema

* **attack_logs:** Saare detected attacks ki details (IP, Payload, Risk Level).
* **user_activity:** Har user ka activity path track karne ke liye.



### System Architecture (Logic Flow)

Jab koi user request bhejta hai, toh system ye steps follow karta hai:

1. **Traffic Filtering:** Pehle Middleware check karta hai ki IP `127.0.0.1` (Admin) hai ya nahi.
2. **AI Analysis:** Agar IP unknown hai, toh user input ko `vectorizer.pkl` ke zariye transform karke `cyber_ai_model.pkl` ko bheja jata hai.
3. **Decision Making:** - **Safe:** User ko normal home page dikhaya jata hai.
* **Malicious:** Hacker ko Honeypot par divert karke uski IP `blacklist.json` mein lock kar di jati hai.


4. **Instant Response:** Database update hota hai, Email trigger hota hai, aur Dashboard par live update dikhta hai.

### Modern Security vs. Our AI System

| Feature | Traditional Firewall | Our AI Defense |
| --- | --- | --- |
| **Detection** | Signature-based (Old) | Pattern-based (AI Learning) |
| **Reaction** | Simple Block | Honeypot Deception |
| **Reporting** | Static Logs | Real-time Dashboard & Email |
| **Testing** | Hard to test safely | Built-in Whitelisting |

---