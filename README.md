# Job Finder

A small Python pipeline that runs every morning on GitHub Actions, finds fresh
tech jobs in Bengaluru on seven job boards, scores them against my profile with
an LLM, and sends the top 5 from each board to my Telegram.

```
Naukri, LinkedIn, Wellfound, Instahyre, Internshala, Indeed (Apify) + Adzuna API
  -> dedupe (SQLite) -> rule filter -> LLM score (Groq) -> top 5 per board -> Telegram
```

## Why it is built this way

- **Pipeline, not an agent.** The steps never change, so fixed code is cheaper
  and more reliable than letting a model decide what to do next. The LLM is used
  for the one step that needs judgment: reading a job description.
- **Rules before the LLM.** Senior titles, "3+ years", fee requests and agency
  postings are removed with regex first. On a typical run this cuts about half
  the jobs before any LLM call, which keeps it inside Groq's free daily limit.
- **Model fallback.** Each Groq model has its own daily quota. When one runs out,
  the scorer moves to the next model in `config.GROQ_MODELS`.
- **Nothing gets lost.** A job is saved to the database only after it is scored,
  so jobs left over when the quota runs out are picked up on the next run.
- **Pluggable sources.** Each file in `sources/` returns jobs in the same shape,
  so adding a new job board does not touch the rest of the code.
- **Structured data first.** When a board states the experience it wants, or
  that a consultant posted the job, the filter uses that field directly
  instead of guessing from the text.
- **Fair scoring order.** Jobs are scored round-robin across boards, so if the
  daily LLM quota runs out, every board still gets some of its jobs scored.
- **Cost caps.** Each Apify run passes a hard spending cap. The whole setup
  stays inside Apify's free monthly credit.

## Files

| File | What it does |
|---|---|
| `main.py` | Runs the pipeline |
| `sources/*.py` | One file per job board; Apify boards share `apify_common.py` |
| `filters.py` | Rule-based filter: seniority, years asked, scam signs, agencies |
| `scorer.py` | LLM scoring with JSON output and model fallback |
| `db.py` | SQLite store for dedupe and status |
| `telegram_bot.py` | Formats and sends the Telegram message |
| `config.py` | Queries, limits, models |
| `profile.md` | The profile the LLM scores against |

## Run locally

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env      # fill in your keys
python main.py --dry        # print only, no Telegram
python main.py
```

On GitHub, the same keys go in Settings > Secrets and variables > Actions.
