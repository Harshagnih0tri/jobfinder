"""Ek baar chalane wala helper: .env ke token se tumhara Telegram chat ID nikaalta hai.

Pehle apne bot ko Telegram pe "hi" bhejo, phir chalao:  python get_chat_id.py
"""
import os

import requests
from dotenv import load_dotenv

load_dotenv()
token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()

if not token:
    print("TELEGRAM_BOT_TOKEN .env mein nahi mila. .env kholo, token daalo, Ctrl+S dabao.")
    raise SystemExit

if ":" not in token or token.startswith("<") or " " in token:
    print("Token ka format galat lag raha hai. Sahi format: 7123456789:AAH... (bina < > aur space ke)")
    raise SystemExit

data = requests.get(f"https://api.telegram.org/bot{token}/getUpdates", timeout=30).json()

if not data.get("ok"):
    print("Telegram ne token reject kiya:", data.get("description"))
    print("BotFather mein /mybots -> apna bot -> API Token se dobara copy karo.")
    raise SystemExit

chats = {u["message"]["chat"]["id"] for u in data["result"] if "message" in u}
if not chats:
    print("Token sahi hai, par koi message nahi mila. Bot ko Telegram pe 'hi' bhejo aur dobara chalao.")
else:
    for chat_id in chats:
        print("Tumhara chat ID:", chat_id)
    print("Ise .env mein TELEGRAM_CHAT_ID= ke aage daalo.")
