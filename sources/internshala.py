"""Internshala (fresher jobs), Apify actor blackfalcondata/internshala-scraper (~$0.3 per 1000)."""
import re

import config
from sources.apify_common import make_job, run

NAME = "Internshala"


def fetch_all():
    jobs = []
    for q in config.APIFY_QUERIES:
        items = run("blackfalcondata/internshala-scraper", {
            "query": q,
            "location": "bangalore",
            "listingType": "job",          # internship nahi, fresher jobs
            "maxResults": config.APIFY_RESULTS_PER_QUERY,
            "includeDetails": True,
            "descriptionFormat": "text",
            "descriptionMaxLength": 1500,
            "maxPages": 1,
        })
        for r in items:
            m = re.search(r"\d+", r.get("experienceText") or "")
            jobs.append(make_job(
                NAME, r.get("jobId"), r.get("title"), r.get("company"),
                r.get("location"), r.get("canonicalUrl") or r.get("applyUrl"),
                description=r.get("description", ""),
                min_years=int(m.group()) if m else None,
            ))
    return jobs
