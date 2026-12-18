"""Yahan LLM aata hai. Pipeline ka sirf YE step 'sochne' wala hai, baaki sab fixed code hai.

LLM ko profile + job do, wo JSON mein score aur reason lautaye.
JSON isliye, taaki code usse seedha padh sake (free text parse karna mushkil hota hai).
"""
import json
import os
import time

import groq
from groq import Groq

_client = None


def _get_client():
    global _client
    if _client is None:
        _client = Groq(api_key=os.environ["GROQ_API_KEY"].strip())   # strip: copy-paste ka extra space/Enter hatao
    return _client


PROMPT = """You screen jobs for one candidate. Read the profile and the job, then
score how good a fit the job is from 0 to 10.

10 = apply today. 6 = worth applying. 0-3 = clearly wrong (too senior, wrong field, scam).
Judge experience by what the description asks, not by the title.

Also judge if the posting looks GENUINE: a real, named company hiring for a real tech role.
Not genuine = vague role, no real company, too-good pay for a fresher, asks money,
mass "100 openings" hiring by an agency, MLM, or text that reads like a copy-paste scam.
If not genuine, score must be 0.

Reply with JSON only:
{{"genuine": <true|false>, "score": <int>, "reason": "<one short line, max 15 words>"}}

PROFILE:
{profile}

JOB:
Title: {title}
Company: {company}
Location: {location}
Description: {description}
"""


class OutOfQuota(Exception):
    """Saare models ki free limit khatam. Aaj ke liye scoring band."""


_model_idx = 0   # abhi kaunsa model use ho raha hai (config.GROQ_MODELS mein index)


def _next_model(models, why):
    global _model_idx
    _model_idx += 1
    if _model_idx >= len(models):
        raise OutOfQuota(why)
    print(f"    {why} -> ab {models[_model_idx]} use karunga", flush=True)


def score(job, profile, models):
    # Lamba description = zyada tokens = free limit jaldi khatam. 1500 chars kaafi hain.
    job = {**job, "description": job["description"][:1500]}
    prompt = PROMPT.format(profile=profile, **job)

    waits = 0
    while True:
        model = models[_model_idx]
        try:
            resp = _get_client().chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                response_format={"type": "json_object"},
                temperature=0,       # same job ko har baar same score mile
            )
            break
        except groq.RateLimitError as e:
            msg = str(e).lower()
            # Har model ki limit alag hai. Din ki limit khatam = rukne ka fayda nahi, agla model lo.
            if "per day" in msg or waits >= 3:
                _next_model(models, f"{model} ki free limit khatam")
                waits = 0
                continue
            # Minute wali limit: thoda ruko, phir try karo
            waits += 1
            print(f"    Groq minute limit, {20 * waits}s ruk raha hoon (atka nahi hai)...", flush=True)
            time.sleep(20 * waits)
        except groq.NotFoundError:
            _next_model(models, f"{model} Groq pe nahi hai")

    try:
        data = json.loads(resp.choices[0].message.content)
        if data.get("genuine") is False:
            return 0, "not genuine: " + str(data.get("reason", ""))
        return int(data["score"]), str(data["reason"])
    except (ValueError, KeyError, TypeError):
        return 0, "could not score"
