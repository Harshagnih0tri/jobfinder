"""Indeed, Apify actor valig/indeed-jobs-scraper (~$0.1 per 1000 jobs)."""
import config
from sources.apify_common import make_job, run

NAME = "Indeed"


def fetch_all():
    jobs = []
    for q in config.APIFY_QUERIES:
        items = run("valig/indeed-jobs-scraper", {
            "country": "in",
            "title": q,
            "location": "Bengaluru",
            "datePosted": "3",
            "limit": config.APIFY_RESULTS_PER_QUERY,
        })
        for r in items:
            employer = r.get("employer") or {}
            loc = r.get("location") or {}
            desc = r.get("description") or {}
            jobs.append(make_job(
                NAME, r.get("key"), r.get("title"), employer.get("name"),
                loc.get("city") or "Bengaluru",
                r.get("url"),                      # Indeed ka page, jahan tumhari ID hai
                description=desc.get("text", ""),
                agency=r.get("isPlacement"),
            ))
    return jobs
