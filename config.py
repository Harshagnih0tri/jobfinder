"""All settings in one place."""

# Each query is a separate search. More queries find more jobs but use more API calls.
SEARCH_QUERIES = [
    # Adzuna matches every word of the query, so "fresher" is left out: most posts do not
    # use that word. The filter and the LLM handle experience later.
    "software engineer",
    "python developer",
    "machine learning",
    "AI engineer",
    "backend developer",
    "full stack developer",
    "frontend developer",
    "data analyst",
    "devops engineer",
    "graduate engineer trainee",
]

# Queries for the Apify platforms (Naukri, LinkedIn, Indeed, Internshala, Instahyre).
# Each query is a paid Apify run, so keep them few and broad.
# Costs about $4 a month, inside the $5 free credit. Check Apify billing before adding more.
APIFY_QUERIES = [
    "software engineer",
    "python developer",
    "machine learning engineer",
    "data analyst",
]
APIFY_RESULTS_PER_QUERY = 8
INSTAHYRE_MAX = 15

LOCATION = "bangalore"
# Jobs asking for more years than this are dropped before the LLM.
MAX_YEARS = 2

MAX_DAYS_OLD = 3          # only jobs from the last 3 days
RESULTS_PER_QUERY = 30

# Groq allows about 100 free requests per model per day. Jobs left over are not saved
# to the database, so the next run scores them.
MAX_SCORE_PER_SOURCE = 15     # most jobs to score per platform

TOP_N = 5                 # jobs per platform to send on Telegram
MIN_SCORE = 6             # out of 10; lower scores are not sent

# Free Groq models, in order. Each has its own daily quota, so when one runs out the
# scorer moves to the next. Remove a model from the list if Groq retires it.
GROQ_MODELS = [
    "openai/gpt-oss-120b",
    "openai/gpt-oss-20b",
    "llama-3.1-8b-instant",
]

DB_PATH = "jobs.db"
