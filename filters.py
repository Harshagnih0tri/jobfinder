"""Rule-based filter that runs before the LLM.

A simple rule can catch "Senior" in the title or "5+ years" in the text, so there is
no reason to spend LLM quota on those jobs. The LLM only sees what passes this filter.
"""
import re

import config

SENIOR_TITLE = re.compile(
    r"\b(senior|sr\.?|lead|principal|staff|architect|manager|head|director|vp)\b", re.I)

# "3+ years", "3-5 years", "3 to 5 yrs", "minimum 4 years" -> the first number is the minimum experience
YEARS = re.compile(
    r"(\d{1,2})\s*\+?\s*(?:-|–|to)?\s*(?:\d{1,2})?\s*\+?\s*(?:years?|yrs?)", re.I)


# Clear signs of a scam or fake job. Any match rejects the job.
SCAM = re.compile(
    r"registration (fee|charge)|security deposit|refundable|training fee|pay(ment)? (of )?rs"
    r"|processing fee|deposit amount|whatsapp|telegram group|no interview|direct joining"
    r"|earn \d+|per day earning|daily payment|data entry|typing job|copy[- ]paste"
    r"|@gmail\.com|@yahoo\.|@outlook\.com|bond of|service agreement of",
    re.I)

# No company name, or a placement agency: the real employer is unknown.
SHADY_COMPANY = re.compile(
    r"^(unknown|confidential|hidden|not disclosed|n/?a)$|placement|manpower|staffing|hr (solutions|services|consultan)|recruitment|job consultan",
    re.I)


def min_years_asked(text):
    nums = [int(m.group(1)) for m in YEARS.finditer(text)]
    nums = [n for n in nums if n <= 15]       # ignore junk such as "2026 years"
    return min(nums) if nums else None


def reject_reason(job):
    """Return the reason to reject a job, or None to keep it."""
    text = f"{job['title']} {job['description']}"
    if SHADY_COMPANY.search(job["company"].strip()):
        return "company unclear / agency"
    m = SCAM.search(text)
    if m:
        return f"scam sign: {m.group(0)}"
    if job.get("agency"):
        return "agency/consultant posted"
    if SENIOR_TITLE.search(job["title"]):
        return "senior title"
    if job.get("seniority") in ("Mid-Senior level", "Director", "Executive"):
        return f"seniority: {job['seniority']}"
    # Experience given by the platform itself is the most reliable.
    if job.get("min_years") is not None and job["min_years"] > config.MAX_YEARS:
        return f"asks {job['min_years']}+ years"
    years = min_years_asked(text)
    if years is not None and years > config.MAX_YEARS:
        return f"asks {years}+ years"
    return None
