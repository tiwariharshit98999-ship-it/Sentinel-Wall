from flask import Flask, request, render_template, redirect, url_for, jsonify, Response
import pickle
import json
import sqlite3
import csv
import io
import os
import smtplib
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

app = Flask(__name__)

# --- 1. CONFIGURATION ---
limiter = Limiter(get_remote_address, app=app, default_limits=["50 per minute"], storage_uri="memory://")

try:
    model = pickle.load(open('cyber_ai_model.pkl', 'rb'))
    vectorizer = pickle.load(open('vectorizer.pkl', 'rb'))
except Exception as e:
    print(f"❌ Model Load Error: {e}")

EMAIL_ADDRESS = os.getenv("Email_address")
EMAIL_PASSWORD = os.getenv("Email_password")
RECEIVER_EMAIL = "useremail@gmail.com"

# --- 2. DATABASE HELPERS ---
def init_db():
    conn = sqlite3.connect('attacks.db')
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS attack_logs 
        (id INTEGER PRIMARY KEY AUTOINCREMENT, ip TEXT, payload TEXT, 
        attack_type TEXT, risk_level TEXT, timestamp DATETIME)''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS user_activity 
        (id INTEGER PRIMARY KEY AUTOINCREMENT, ip TEXT, action TEXT, timestamp DATETIME)''')
    conn.commit()
    conn.close()

init_db()

def log_attack(ip, payload, p_type):
    # LOCALHOST WHITELIST: Isko database mein log nahi karenge testing ke liye
    if ip == "127.0.0.1" or ip == "localhost":
        print(f"🛡️ Whitelist Alert: Attack by {ip} ignored for testing.")
        return

    try:
        conn = sqlite3.connect('attacks.db')
        cursor = conn.cursor()
        risk = "High" if any(x in str(payload).upper() for x in ["SELECT", "DROP", "DELETE", "<SCRIPT>", "UNION"]) else "Medium"
        cursor.execute('INSERT INTO attack_logs (ip, payload, attack_type, risk_level, timestamp) VALUES (?, ?, ?, ?, ?)',
                       (ip, payload, p_type, risk, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        conn.commit()
        conn.close()
        blacklist_ip(ip)
        try:
            send_email_alert(ip, p_type, payload)
        except: print("❌ Email notification failed.")
    except Exception as e: print(f"❌ DB Log Error: {e}")

def log_user_action(ip, action):
    try:
        conn = sqlite3.connect('attacks.db')
        cursor = conn.cursor()
        cursor.execute('INSERT INTO user_activity (ip, action, timestamp) VALUES (?, ?, ?)',
                       (ip, action, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        conn.commit()
        conn.close()
    except: pass

def blacklist_ip(ip):
    try:
        ips = []
        try:
            with open('blacklist.json', 'r') as f: ips = json.load(f)
        except: pass
        if ip not in ips:
            ips.append(ip)
            with open('blacklist.json', 'w') as f: json.dump(ips, f)
    except: pass

def send_email_alert(ip, attack_type, payload):
    try:
        msg = MIMEMultipart()
        msg['From'] = EMAIL_ADDRESS
        msg['To'] = RECEIVER_EMAIL
        msg['Subject'] = f"🚨 SECURITY ALERT: {attack_type} Detected!"
        body = f"Attack Blocked!\nIP: {ip}\nType: {attack_type}\nPayload: {payload}\nTime: {datetime.now()}"
        msg.attach(MIMEText(body, 'plain'))
        server = smtplib.SMTP('smtp.gmail.com', 587, timeout=10)
        server.starttls()
        server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
        server.send_message(msg)
        server.quit()
        print("✅ Alert Email Sent!")
    except: pass

# --- 3. MIDDLEWARE (Single Function for Protection) ---
@app.before_request
def check_ip():
    client_ip = request.remote_addr
    # Localhost hamesha allowed hai
    if client_ip == "127.0.0.1" or client_ip == "localhost":
        return

    exempt = ['dashboard', 'static', 'get_stats', 'unblock_ip', 'export_logs', 'blocked', 'api_logs', 'api_user_activity']
    if request.endpoint in exempt:
        return

    try:
        with open('blacklist.json', 'r') as f:
            if client_ip in json.load(f):
                return render_template('blocked.html')
    except: pass

# --- 4. ROUTES ---
@app.route('/')
def index():
    log_user_action(request.remote_addr, "Visited Home Page")
    return render_template('index.html')


@app.route('/login', methods=['POST'])
@limiter.limit("10 per minute")
def login():
    user_input = request.form.get('username')
    ip_address = request.remote_addr

    # Check: Agar localhost hai toh login hone do par LOG MAT KARO
    if ip_address == "127.0.0.1":
        return redirect(url_for('dashboard'))

    # ... baaki AI prediction logic yahan aayega ...

    # 2. AI PREDICTION: Baaki sab ke liye
    input_vector = vectorizer.transform([user_input])
    prediction = model.predict(input_vector)[0]

    if prediction == 1:
        a_type = "SQL Injection" if "SELECT" in user_input.upper() or "'" in user_input else "XSS Attack"
        log_attack(ip_address, user_input, a_type)
        return redirect(url_for('honeypot'))

    # 3. NORMAL USER: Agar sab sahi hai toh Home Page par bhej do
    log_user_action(ip_address, f"Normal User Logged In: {user_input}")
    return redirect(url_for('index'))  # Ya yahan bhi 'dashboard' likh sakte hain

@app.route('/dashboard')
def dashboard():
    conn = sqlite3.connect('attacks.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM attack_logs ORDER BY id DESC")
    all_attacks = cursor.fetchall()
    conn.close()
    return render_template('dashboard.html', attacks=all_attacks)

@app.route('/api/logs')
def api_logs():
    conn = sqlite3.connect('attacks.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM attack_logs ORDER BY id DESC")
    logs = cursor.fetchall()
    conn.close()
    return jsonify(logs)

@app.route('/api/user-activity')
def api_user_activity():
    conn = sqlite3.connect('attacks.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM user_activity ORDER BY id DESC LIMIT 50")
    activity = cursor.fetchall()
    conn.close()
    return jsonify(activity)

@app.route('/api/stats')
def get_stats():
    conn = sqlite3.connect('attacks.db')
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM attack_logs")
    total = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM attack_logs WHERE risk_level='High'")
    high = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM attack_logs WHERE risk_level='Medium'")
    medium = cursor.fetchone()[0]
    cursor.execute("SELECT timestamp, id FROM attack_logs ORDER BY id DESC LIMIT 10")
    graph_data = cursor.fetchall()
    conn.close()
    return jsonify({"total": total, "high": high, "medium": medium, "safe": max(5, 100 - (total * 2)), "graph": graph_data})

@app.route('/api/unblock/<ip>', methods=['POST'])
def unblock_ip(ip):
    try:
        with open('blacklist.json', 'r') as f:
            ips = json.load(f)
        if ip in ips:
            ips.remove(ip)
            with open('blacklist.json', 'w') as f:
                json.dump(ips, f)
            return jsonify({"status": "success", "message": f"IP {ip} Unblocked"})
    except: pass
    return jsonify({"status": "error", "message": "IP not found"}), 404

@app.route('/api/export-logs')
def export_logs():
    conn = sqlite3.connect('attacks.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM attack_logs ORDER BY timestamp DESC")
    rows = cursor.fetchall()
    conn.close()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['ID', 'IP Address', 'Payload', 'Attack Type', 'Risk Level', 'Timestamp'])
    writer.writerows(rows)
    return Response(output.getvalue(), mimetype="text/csv",
                    headers={"Content-disposition": "attachment; filename=report.csv"})

@app.route('/honeypot')
def honeypot(): return render_template('honeypot.html')

@app.route('/blocked')
def blocked(): return render_template('blocked.html')
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)