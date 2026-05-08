import os
import sys
import subprocess
from app import app


def check_env():
    print("🔍 Initializing AI Cyber Defense System...")

    # 1. Check if AI Model exists
    if not os.path.exists('cyber_ai_model.pkl') or not os.path.exists('vectorizer.pkl'):
        print("⚠️  AI Model files not found! Running model_trainer.py first...")
        subprocess.run([sys.executable, 'model_trainer.py'])
    else:
        print("✅ AI Model Loaded Successfully.")

    # 2. Check if Blacklist file exists
    if not os.path.exists('blacklist.json'):
        with open('blacklist.json', 'w') as f:
            import json
            json.dump([], f)
        print("✅ Created new blacklist.json file.")

    # 3. Check for Data directory
    if not os.path.exists('data/malicious_phrases.csv'):
        print("❌ Error: 'data/malicious_phrases.csv' is missing. Please add it.")
        return False

    return True


def launch_system():
    if check_env():
        print("\n" + "=" * 50)
        print("🛡️  AI-BASED CYBER DEFENSE SYSTEM IS LIVE")
        print(f"📡 Monitoring Traffic on: http://0.0.0.0:5000")
        print("📊 Admin Dashboard: http://127.0.0.1:5000/dashboard")
        print("=" * 50 + "\n")

        # Launch Flask App
        app.run(host='0.0.0.0', port=5000, debug=False)


if __name__ == "__main__":
    launch_system()