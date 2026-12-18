"""Instahyre, Apify actor getascraper/instahyre-jobs-scraper (~$2 per 1000 with details)."""
import config
from sources.apify_common import make_job, run

NAME = "Instahyre"


def fetch_all():
    items = run("getascraper/instahyre-jobs-scraper", {
        "jobFunctionSlugs": [],             # khaali = saari tech functions
        "locations": ["Bangalore"],
        "keywords": config.APIFY_QUERIES,
        "keywordMatch": "any",
        "includeDetails": True,             # experience aur description ke liye zaroori
        "excludeAgencyPosted": True,
        "maxItems": config.INSTAHYRE_MAX,
        "maxPages": 3,
    }, max_usd=0.06)
    return [
        make_job(
            NAME, r.get("jobId"), r.get("title"), r.get("companyName"),
            ", ".join(r.get("locations") or []), r.get("publicUrl"),
            description=r.get("description", ""),
            min_years=r.get("experienceMin"),
            agency=r.get("isAgencyPosted"),
        )
        for r in items
    ]
