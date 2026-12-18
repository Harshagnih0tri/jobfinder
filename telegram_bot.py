"""Telegram pe message bhejna. Sirf ek HTTP call hai, koi library nahi chahiye."""
import html
import os
import requests


def format_jobs(jobs, platform=""):
    if not jobs:
        return "Aaj koi achhi nayi job nahi mili. Kal phir dekhte hain."

    title = f"{platform}: top {len(jobs)}" if platform else f"Aaj ki top {len(jobs)} jobs"
    lines = [f"<b>{html.escape(title)}</b>\n"]
    for i, j in enumerate(jobs, 1):
        e = html.escape
        lines.append(
            f"{i}. <b>{e(j['title'])}</b>\n"
            f"   {e(j['company'])} · {e(j['location'])}\n"
            f"   Score {j['score']}/10: {e(j['reason'])}\n"
            f"   <a href=\"{e(j['url'])}\">Apply on {e(j['source'])}</a>\n"
        )
    return "\n".join(lines)


def send(text):
    token = os.environ["TELEGRAM_BOT_TOKEN"].strip()
    if " " in token or ":" not in token:
        raise SystemExit("TELEGRAM_BOT_TOKEN galat hai: beech mein space hai ya ':' missing hai. .env check karo.")
    resp = requests.post(
        f"https://api.telegram.org/bot{token}/sendMessage",
        json={
            "chat_id": os.environ["TELEGRAM_CHAT_ID"].strip(),
            "text": text[:4000],              # Telegram ki limit 4096 hai
            "parse_mode": "HTML",
            "disable_web_page_preview": True,
        },
        timeout=30,
    )
    # raise_for_status() mat use karo: wo error mein poora URL (yaani token) print kar deta hai.
    if not resp.ok:
        raise SystemExit(f"Telegram error {resp.status_code}: {resp.json().get('description', '')}")
