"""Hard filter: LLM se PEHLE chalta hai.

Kyun? Jo cheez simple rule se pakki pata chal jaaye (title mein "Senior", ya "5+ years"),
uske liye LLM ko paisa/limit kharch karna bekaar hai. Aur rule kabhi "bhoolta" nahi.
LLM sirf un jobs ko dekhega jo is filter se paas ho jaayein.
"""
import re

import config

SENIOR_TITLE = re.compile(
    r"\b(senior|sr\.?|lead|principal|staff|architect|manager|head|director|vp)\b", re.I)

# "3+ years", "3-5 years", "3 to 5 yrs", "minimum 4 years" -> pehla number = minimum experience
YEARS = re.compile(
    r"(\d{1,2})\s*\+?\s*(?:-|–|to)?\s*(?:\d{1,2})?\s*\+?\s*(?:years?|yrs?)", re.I)


# Scam / fake job ke pakke nishaan. Inme se kuch bhi mila to job seedha bahar.
SCAM = re.compile(
    r"registration (fee|charge)|security deposit|refundable|training fee|pay(ment)? (of )?rs"
    r"|processing fee|deposit amount|whatsapp|telegram group|no interview|direct joining"
    r"|earn \d+|per day earning|daily payment|data entry|typing job|copy[- ]paste"
    r"|@gmail\.com|@yahoo\.|@outlook\.com|bond of|service agreement of",
    re.I)

# Company naam hi nahi, ya placement agency hai = asli company ka pata nahi.
SHADY_COMPANY = re.compile(
    r"^(unknown|confidential|hidden|not disclosed|n/?a)$|placement|manpower|staffing|hr (solutions|services|consultan)|recruitment|job consultan",
    re.I)


def min_years_asked(text):
    nums = [int(m.group(1)) for m in YEARS.finditer(text)]
    nums = [n for n in nums if n <= 15]       # "2026 years" jaise kachre ko ignore karo
    return min(nums) if nums else None


def reject_reason(job):
    """Job hatani ho to wajah lautao, warna None."""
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
    # Platform ne experience khud bataya ho to wahi sabse pakka hai
    if job.get("min_years") is not None and job["min_years"] > config.MAX_YEARS:
        return f"asks {job['min_years']}+ years"
    years = min_years_asked(text)
    if years is not None and years > config.MAX_YEARS:
        return f"asks {years}+ years"
    return None
