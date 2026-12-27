"""LLM scoring. This is the only step that needs judgment, the rest is fixed code.

The LLM gets the profile and one job, and returns a score and a reason as JSON,
because JSON is easy for the code to read and free text is not.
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
        _client = Groq(api_key=os.environ["GROQ_API_KEY"].strip())   # strip: a pasted key can carry a stray space or newline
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
    """Every model has used up its free quota, so scoring stops for today."""


_model_idx = 0   # index of the current model in config.GROQ_MODELS


def _next_model(models, why):
    global _model_idx
    _model_idx += 1
    if _model_idx >= len(models):
        raise OutOfQuota(why)
    print(f"    {why} -> switching to {models[_model_idx]}", flush=True)


def score(job, profile, models):
    # Long descriptions use up the free quota faster. 1500 characters are enough.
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
                temperature=0,       # keeps scores consistent between runs
            )
            break
        except groq.RateLimitError as e:
            msg = str(e).lower()
            # Each model has its own quota. Waiting does not help with a daily limit, so switch.
            if "per day" in msg or waits >= 3:
                _next_model(models, f"{model} is out of free quota")
                waits = 0
                continue
            # Per-minute limit: wait a little and try again.
            waits += 1
            print(f"    Groq per-minute limit, waiting {20 * waits}s...", flush=True)
            time.sleep(20 * waits)
        except groq.NotFoundError:
            _next_model(models, f"{model} is not available on Groq")

    try:
        data = json.loads(resp.choices[0].message.content)
        if data.get("genuine") is False:
            return 0, "not genuine: " + str(data.get("reason", ""))
        return int(data["score"]), str(data["reason"])
    except (ValueError, KeyError, TypeError):
        return 0, "could not score"
