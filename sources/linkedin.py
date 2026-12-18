"""LinkedIn, Apify actor valig/linkedin-jobs-scraper (~$0.4 per 1000 jobs).
Login nahi karta, sirf public job listings padhta hai. Tumhare account pe koi asar nahi.
"""
import config
from sources.apify_common import make_job, run

NAME = "LinkedIn"


def fetch_all():
    jobs = []
    for q in config.APIFY_QUERIES:
        items = run("valig/linkedin-jobs-scraper", {
            "keywords": q,
            "location": "Bengaluru",
            "datePosted": "r86400",     # pichhle 24 ghante
            "limit": config.APIFY_RESULTS_PER_QUERY,
        })
        for r in items:
            jobs.append(make_job(
                NAME, r.get("id"), r.get("title"), r.get("companyName"),
                r.get("location"), r.get("url"),
                description=r.get("description", ""),
                seniority=r.get("experienceLevel", ""),
            ))
    return jobs
