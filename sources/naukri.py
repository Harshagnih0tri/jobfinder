"""Naukri, Apify actor valig/naukri-jobs-scraper (~$0.4 per 1000 jobs)."""
import config
from sources.apify_common import make_job, run, to_int

NAME = "Naukri"


def fetch_all():
    jobs = []
    for q in config.APIFY_QUERIES:
        items = run("valig/naukri-jobs-scraper", {
            "keywords": q,
            "location": "bangalore",
            "jobAge": "3",
            "experience": 0,          # Naukri ka apna filter: fresher ke liye dikhne wali jobs
            "sort": "f",              # nayi pehle
            "limit": config.APIFY_RESULTS_PER_QUERY,
        })
        for r in items:
            company = r.get("company") or {}
            exp = r.get("experience") or {}
            desc = (r.get("description") or {})
            jobs.append(make_job(
                NAME, r.get("id"), r.get("title"), company.get("name"),
                ", ".join(l.get("label", "") for l in r.get("locations") or []),
                r.get("url"),
                description=desc.get("full") or desc.get("short") or "",
                min_years=to_int(exp.get("minimum")),
                agency=r.get("consultant"),
            ))
    return jobs
