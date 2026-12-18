"""Source 1: Adzuna API (free). Baad mein LinkedIn/Naukri ke liye isi folder mein nayi file banegi.

Har source ka kaam ek hi hai: jobs laao aur SAME format mein lautao.
Isse baaki code ko fark nahi padta ki job kahan se aayi.
"""
import os

import requests

import config

NAME = "Adzuna"

URL = "https://api.adzuna.com/v1/api/jobs/in/search/1"


def fetch(query, location, max_days_old, results):
    params = {
        "app_id": os.environ["ADZUNA_APP_ID"].strip(),
        "app_key": os.environ["ADZUNA_APP_KEY"].strip(),
        "what": query,
        "where": location,
        "max_days_old": max_days_old,
        "results_per_page": results,
        "content-type": "application/json",
    }
    resp = requests.get(URL, params=params, timeout=30)
    resp.raise_for_status()

    jobs = []
    for r in resp.json().get("results", []):
        jobs.append({
            "id": f"adzuna-{r['id']}",
            "title": r.get("title", "").strip(),
            "company": r.get("company", {}).get("display_name", "Unknown"),
            "location": r.get("location", {}).get("display_name", ""),
            "description": r.get("description", ""),
            "url": r.get("redirect_url", ""),
            "source": "Adzuna",
        })
    return jobs


def fetch_all():
    jobs = []
    for q in config.SEARCH_QUERIES:
        jobs += fetch(q, config.LOCATION, config.MAX_DAYS_OLD, config.RESULTS_PER_QUERY)
    return jobs
