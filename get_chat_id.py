"""One-time helper that finds your Telegram chat ID from the token in .env.

Send "hi" to your bot on Telegram first, then run:  python get_chat_id.py
"""
import os

import requests
from dotenv import load_dotenv

load_dotenv()
token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()

if not token:
    print("TELEGRAM_BOT_TOKEN is missing. Add it to .env and save the file.")
    raise SystemExit

if ":" not in token or token.startswith("<") or " " in token:
    print("The token format looks wrong. Expected 7123456789:AAH... without < > or spaces.")
    raise SystemExit

data = requests.get(f"https://api.telegram.org/bot{token}/getUpdates", timeout=30).json()

if not data.get("ok"):
    print("Telegram rejected the token:", data.get("description"))
    print("Copy it again from BotFather: /mybots -> your bot -> API Token.")
    raise SystemExit

chats = {u["message"]["chat"]["id"] for u in data["result"] if "message" in u}
if not chats:
    print("The token works, but there are no messages. Send 'hi' to the bot and run this again.")
else:
    for chat_id in chats:
        print("Your chat ID:", chat_id)
    print("Put it after TELEGRAM_CHAT_ID= in .env.")
