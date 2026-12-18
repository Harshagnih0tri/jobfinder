"""Saari settings ek jagah. Kuch badalna ho to yahin badlo, baaki code ko mat chhedo."""

# Har query alag search banegi. Zyada queries = zyada jobs, par API calls bhi zyada.
SEARCH_QUERIES = [
    # Adzuna query ke SAARE shabd dhoondhta hai, isliye "fresher" mat likho:
    # zyaadatar posts mein wo shabd hota hi nahi. Fresher filter + Groq khud chhaant lete hain.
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

LOCATION = "bangalore"
# Experience: isse zyada saal maangne wali job code hi hata dega (LLM tak nahi jayegi)
MAX_YEARS = 2

MAX_DAYS_OLD = 3          # sirf pichhle 3 din ki jobs
RESULTS_PER_QUERY = 30

# Ek run mein max kitni jobs Groq se score karwani hain (free limit + time bachane ke liye).
# Baaki jobs agle run mein score ho jaayengi, kyunki wo DB mein save nahi hoti.
MAX_TO_SCORE = 40

TOP_N = 5                 # Telegram pe kitni jobs bhejni hain
MIN_SCORE = 6             # 10 mein se isse kam score wali jobs nahi bhejega

# Groq ke free models, order mein. Har model ki din ki limit ALAG hai:
# pehle ki khatam hui to code agla use karega. Koi model hat jaye to list se nikaal do.
GROQ_MODELS = [
    "openai/gpt-oss-120b",
    "openai/gpt-oss-20b",
    "llama-3.1-8b-instant",
]

DB_PATH = "jobs.db"
