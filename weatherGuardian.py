# WeatherGuardian.py
from flask import Flask, request, jsonify
import os
import requests
import threading
import time

app = Flask(__name__)

BOT_TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")

@app.route("/")
def home():
    return "☀️ WeatherGuardian Bot is active!"

def send_message(text, chat_id=None):
    chat = chat_id or CHAT_ID
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {"chat_id": chat, "text": text}
    try:
        requests.post(url, json=payload)
    except Exception as e:
        print("Error sending message:", e)

# Simple polling loop (bot replies to /start and /status)
def telegram_polling():
    last_update_id = None
    while True:
        try:
            url = f"https://api.telegram.org/bot{BOT_TOKEN}/getUpdates"
            params = {"timeout": 30, "offset": last_update_id}
            r = requests.get(url, params=params, timeout=40).json()
            if not r.get("ok"):
                time.sleep(2)
                continue
            for update in r.get("result", []):
                last_update_id = update["update_id"] + 1
                message = update.get("message", {})
                text = message.get("text", "")
                chat_id = message["chat"]["id"]
                if text.startswith("/start"):
                    send_message("👋 Welcome to *WeatherGuardian*! Use /status to check updates.", chat_id)
                elif text.startswith("/status"):
                    send_message("🌡️ WeatherGuardian is ready to receive data.", chat_id)
                else:
                    send_message("🤖 Send /status to check system health.", chat_id)
        except Exception as e:
            print("Polling error:", e)
            time.sleep(5)

def start_polling_thread():
    t = threading.Thread(target=telegram_polling, daemon=True)
    t.start()

if __name__ == "__main__":
    start_polling_thread()
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 10000)))
