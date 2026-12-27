"""Wellfound (startups), Apify actor clearpath/wellfound-api-ppe (~$3 per 1000).
On the free plan this actor reads only the first page (about 15-20 jobs), which is enough.
"""
from sources.apify_common import make_job, run

NAME = "Wellfound"
URL = "https://wellfound.com/role/l/software-engineer/bangalore"


def fetch_all():
    items = run("clearpath/wellfound-api-ppe", {
        "urls": [URL],
        "pageLimit": 1,
        "liteMode": True,
    }, max_usd=0.08)
    jobs = []
    for r in items:
        # Lite mode has no description, so the company's one-liner is used instead.
        desc = f"{r.get('company_high_concept') or ''} {r.get('description_snippet') or ''}"
        jobs.append(make_job(
            NAME, r.get("id"), r.get("title"), r.get("company_name"),
            ", ".join(dict.fromkeys(r.get("location_names") or [])), r.get("url"),
            description=desc.strip(),
            min_years=r.get("years_experience_min"),
        ))
    return jobs
