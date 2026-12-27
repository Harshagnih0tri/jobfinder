"""SQLite tracker, so a job that was seen once does not come back.

A job is a duplicate if it has:
1. the same id (same job on the same platform), or
2. the same company and title (one job posted on LinkedIn and Naukri)
"""
import sqlite3
from datetime import date


def connect(path):
    con = sqlite3.connect(path)
    con.execute("""
        CREATE TABLE IF NOT EXISTS jobs (
            id TEXT PRIMARY KEY,
            dedupe_key TEXT,
            title TEXT, company TEXT, location TEXT, url TEXT, source TEXT,
            score INTEGER, reason TEXT,
            status TEXT DEFAULT 'new',     -- new / sent / applied / rejected
            seen_on TEXT
        )
    """)
    return con


def dedupe_key(job):
    return f"{job['company'].lower().strip()}|{job['title'].lower().strip()}"


def is_new(con, job):
    row = con.execute(
        "SELECT 1 FROM jobs WHERE id = ? OR dedupe_key = ?",
        (job["id"], dedupe_key(job)),
    ).fetchone()
    return row is None


def save(con, job, score, reason, status):
    con.execute(
        "INSERT OR IGNORE INTO jobs VALUES (?,?,?,?,?,?,?,?,?,?,?)",
        (job["id"], dedupe_key(job), job["title"], job["company"], job["location"],
         job["url"], job["source"], score, reason, status, date.today().isoformat()),
    )
    con.commit()
