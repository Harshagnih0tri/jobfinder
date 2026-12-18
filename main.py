"""Job Finder pipeline: fetch -> dedupe -> score -> top N -> Telegram.

Chalao:  python main.py          (asli run, Telegram pe bhejega)
         python main.py --dry    (sirf terminal pe dikhayega, Telegram nahi)
"""
import sys
from pathlib import Path

from dotenv import load_dotenv

import config
import db
import filters
import scorer
import telegram_bot
from sources import adzuna

SOURCES = [adzuna]   # naya source banao to bas yahan jod do


def main(dry=False):
    load_dotenv()
    profile = Path("profile.md").read_text(encoding="utf-8")
    con = db.connect(config.DB_PATH)

    # 1. Fetch: har source se har query ki jobs
    fetched = []
    for source in SOURCES:
        for q in config.SEARCH_QUERIES:
            try:
                fetched += source.fetch(q, config.LOCATION, config.MAX_DAYS_OLD,
                                        config.RESULTS_PER_QUERY)
            except Exception as e:   # ek source fail ho to baaki chalte rahein
                print(f"[skip] {source.__name__} '{q}': {e}")
    print(f"Fetched: {len(fetched)}")

    # 2. Dedupe: jo pehle dekh chuke ya aaj do baar aayi, hatao
    new_jobs, seen_now = [], set()
    for job in fetched:
        key = db.dedupe_key(job)
        if key in seen_now or not db.is_new(con, job):
            continue
        seen_now.add(key)
        new_jobs.append(job)
    print(f"New: {len(new_jobs)}")

    # 2b. Hard filter: senior / 3+ saal wali jobs yahin hata do (LLM ki limit bachti hai)
    kept = []
    for job in new_jobs:
        why = filters.reject_reason(job)
        if why:
            if not dry:
                db.save(con, job, 0, why, "filtered")
        else:
            kept.append(job)
    print(f"After experience filter: {len(kept)} (removed {len(new_jobs) - len(kept)})")
    new_jobs = kept

    # 3. Score: sirf nayi jobs pe LLM chalao, aur ek run mein max MAX_TO_SCORE
    new_jobs = new_jobs[:config.MAX_TO_SCORE]
    total = len(new_jobs)
    scored = []
    for i, job in enumerate(new_jobs, 1):
        print(f"  [{i}/{total}] scoring...", end="\r", flush=True)
        try:
            job["score"], job["reason"] = scorer.score(job, profile, config.GROQ_MODELS)
        except scorer.OutOfQuota:
            # Baaki jobs save NAHI hongi, to kal ke run mein phir se aayengi. Kuch nahi chhootega.
            print(f"\n  Aaj ki Groq limit khatam. {total - i + 1} jobs kal score hongi.")
            break
        scored.append(job)
        print(f"  [{i}/{total}] {job['score']:>2}/10  {job['title'][:45]} @ {job['company'][:22]}")
    new_jobs = scored   # sirf score hui jobs aage jaayengi aur save hongi

    # 4. Top N chuno
    good = sorted((j for j in new_jobs if j["score"] >= config.MIN_SCORE),
                  key=lambda j: j["score"], reverse=True)
    top = good[:config.TOP_N]

    message = telegram_bot.format_jobs(top)
    if dry:
        print("\n" + message)
        return

    # 5. Bhejo, phir save karo. Save baad mein, taaki send fail ho to kal job dobara aaye.
    telegram_bot.send(message)
    top_ids = {j["id"] for j in top}
    for job in new_jobs:
        db.save(con, job, job["score"], job["reason"],
                "sent" if job["id"] in top_ids else "skipped")
    print(f"Sent {len(top)} jobs to Telegram.")


if __name__ == "__main__":
    main(dry="--dry" in sys.argv)
