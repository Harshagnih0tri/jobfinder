"""Shared code for running Apify actors, used by every Apify platform.

run-sync-get-dataset-items runs an actor and returns its results in one HTTP call.
The token goes in a header, not the URL, so it never shows up in an error message.
"""
import os

import requests


def run(actor, payload, max_usd=0.05, timeout=240):
    token = os.environ.get("APIFY_TOKEN", "").strip()
    if not token:
        raise RuntimeError("APIFY_TOKEN is not set (check .env or GitHub Secrets)")

    resp = requests.post(
        f"https://api.apify.com/v2/acts/{actor.replace('/', '~')}/run-sync-get-dataset-items",
        params={
            "timeout": timeout,
            "maxTotalChargeUsd": max_usd,   # hard spending cap for one run
            "clean": "true",
        },
        json=payload,
        headers={"Authorization": f"Bearer {token}"},
        timeout=timeout + 30,
    )
    if not resp.ok:
        raise RuntimeError(f"Apify {actor} error {resp.status_code}: {resp.text[:200]}")
    return resp.json()


def make_job(source, id, title, company, location, url, description="",
             min_years=None, agency=False, seniority=""):
    """Convert a job from any platform to one common shape."""
    return {
        "id": f"{source.lower()}-{id}",
        "title": (title or "").strip(),
        "company": (company or "Unknown").strip(),
        "location": location or "",
        "description": description or "",
        "url": url or "",
        "source": source,
        "min_years": min_years,      # set when the platform states it; used by the filter
        "agency": bool(agency),      # True when a consultant or agency posted it
        "seniority": seniority or "",
    }


def to_int(x):
    try:
        return int(float(x))
    except (TypeError, ValueError):
        return None
