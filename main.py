"""Job Finder pipeline: har platform se jobs -> dedupe -> filter -> score -> HAR platform ke top 5 -> Telegram.

Chalao:  python main.py          (asli run, Telegram pe bhejega)
         python main.py --dry    (sirf terminal pe dikhayega, Telegram nahi)
"""
import sys
from itertools import zip_longest
from pathlib import Path

from dotenv import load_dotenv

import config
import db
import filters
import scorer
import telegram_bot
from sources import adzuna, indeed, instahyre, internshala, linkedin, naukri, wellfound

# Order matter karta hai: ek hi job do platform pe ho to pehle wale platform mein dikhegi.
SOURCES = [naukri, linkedin, wellfound, instahyre, internshala, indeed, adzuna]


def main(dry=False):
    load_dotenv()
    profile = Path("profile.md").read_text(encoding="utf-8")
    con = db.connect(config.DB_PATH)

    # 1. Fetch: har platform alag. Ek fail ho to baaki chalte rahein.
    fetched = []
    for source in SOURCES:
        try:
            jobs = source.fetch_all()
            print(f"{source.NAME:12} fetched {len(jobs)}")
            fetched += jobs
        except Exception as e:
            print(f"{source.NAME:12} [skip] {e}")

    # 2. Dedupe: jo pehle dekh chuke ya aaj do jagah aayi, hatao
    new_jobs, seen_now = [], set()
    for job in fetched:
        key = db.dedupe_key(job)
        if key in seen_now or not db.is_new(con, job):
            continue
        seen_now.add(key)
        new_jobs.append(job)
    print(f"New: {len(new_jobs)}")

    # 3. Hard filter: senior / 3+ saal / scam / agency yahin hatao (LLM ki limit bachti hai)
    kept = []
    for job in new_jobs:
        why = filters.reject_reason(job)
        if why:
            if not dry:
                db.save(con, job, 0, why, "filtered")
        else:
            kept.append(job)
    print(f"After filter: {len(kept)} (removed {len(new_jobs) - len(kept)})")

    # 4. Platform-wise group, har platform ki max MAX_SCORE_PER_SOURCE
    by_source = {}
    for job in kept:
        by_source.setdefault(job["source"], []).append(job)
    for name in by_source:
        by_source[name] = by_source[name][:config.MAX_SCORE_PER_SOURCE]

    # 5. Score round-robin (Naukri 1, LinkedIn 1, ..., Naukri 2, ...).
    #    Groq limit beech mein khatam ho to bhi har platform ki kuch jobs score ho chuki hongi.
    queue = [j for group in zip_longest(*by_source.values()) for j in group if j]
    scored = []
    for i, job in enumerate(queue, 1):
        print(f"  [{i}/{len(queue)}] scoring...", end="\r", flush=True)
        try:
            job["score"], job["reason"] = scorer.score(job, profile, config.GROQ_MODELS)
        except scorer.OutOfQuota:
            print(f"\n  Aaj ki Groq limit khatam. {len(queue) - i + 1} jobs kal score hongi.")
            break
        scored.append(job)
        print(f"  [{i}/{len(queue)}] {job['score']:>2}/10  {job['source']:11} "
              f"{job['title'][:40]} @ {job['company'][:20]}")

    # 6. Har platform ke top N
    messages, top_ids = [], set()
    for source in SOURCES:
        good = sorted((j for j in scored if j["source"] == source.NAME and j["score"] >= config.MIN_SCORE),
                      key=lambda j: j["score"], reverse=True)[:config.TOP_N]
        if good:
            messages.append(telegram_bot.format_jobs(good, source.NAME))
            top_ids |= {j["id"] for j in good}
    if not messages:
        messages = [telegram_bot.format_jobs([])]

    if dry:
        print("\n" + "\n\n".join(messages))
        return

    # 7. Bhejo, phir save karo. Save baad mein, taaki send fail ho to kal job dobara aaye.
    for m in messages:
        telegram_bot.send(m)
    for job in scored:
        db.save(con, job, job["score"], job["reason"],
                "sent" if job["id"] in top_ids else "skipped")
    print(f"Sent {len(top_ids)} jobs in {len(messages)} messages.")


if __name__ == "__main__":
    main(dry="--dry" in sys.argv)
