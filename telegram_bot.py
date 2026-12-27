"""Send Telegram messages. It is a single HTTP call, so no library is needed."""
import html
import os
import requests


def format_jobs(jobs, platform=""):
    if not jobs:
        return "No good new jobs today. Checking again tomorrow."

    title = f"{platform}: top {len(jobs)}" if platform else f"Top {len(jobs)} jobs today"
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
        raise SystemExit("TELEGRAM_BOT_TOKEN looks wrong: it has a space or no ':'. Check .env.")
    resp = requests.post(
        f"https://api.telegram.org/bot{token}/sendMessage",
        json={
            "chat_id": os.environ["TELEGRAM_CHAT_ID"].strip(),
            "text": text[:4000],              # Telegram's limit is 4096
            "parse_mode": "HTML",
            "disable_web_page_preview": True,
        },
        timeout=30,
    )
    # Do not use raise_for_status(): its error prints the full URL, which contains the token.
    if not resp.ok:
        raise SystemExit(f"Telegram error {resp.status_code}: {resp.json().get('description', '')}")
