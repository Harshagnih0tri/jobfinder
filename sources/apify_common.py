"""Apify actors chalane ka common code. Har platform ki file isi ko use karti hai.

run-sync-get-dataset-items: ek hi HTTP call mein actor chalao aur results lo.
Token URL mein nahi, header mein bhejte hain, taaki error message mein kabhi na dikhe.
"""
import os

import requests


def run(actor, payload, max_usd=0.05, timeout=240):
    token = os.environ.get("APIFY_TOKEN", "").strip()
    if not token:
        raise RuntimeError("APIFY_TOKEN set nahi hai (.env ya GitHub Secrets dekho)")

    resp = requests.post(
        f"https://api.apify.com/v2/acts/{actor.replace('/', '~')}/run-sync-get-dataset-items",
        params={
            "timeout": timeout,
            "maxTotalChargeUsd": max_usd,   # ek run ka max kharcha. Isse zyada kabhi nahi katega.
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
    """Har platform ki job ko ek hi format mein laao."""
    return {
        "id": f"{source.lower()}-{id}",
        "title": (title or "").strip(),
        "company": (company or "Unknown").strip(),
        "location": location or "",
        "description": description or "",
        "url": url or "",
        "source": source,
        "min_years": min_years,      # platform ne experience bataya ho to (filter use karega)
        "agency": bool(agency),      # consultant/agency ne post kiya ho to True
        "seniority": seniority or "",
    }


def to_int(x):
    try:
        return int(float(x))
    except (TypeError, ValueError):
        return None
