"""Writes posts and reply drafts with any OpenAI-compatible chat API."""
import requests
from . import config

SYSTEM = (
    "You write for the Facebook page '{page}' run by {owner}. Language: {lang}. "
    "The page teaches programming and AI to beginners. Tone: friendly, clear, short. "
    "Never invent facts, prices, links or promises. Never share personal data. "
    "If a question is rude, off-topic, or needs the owner's decision, reply exactly: SKIP"
)


def ask(user_prompt, max_tokens=500):
    if not config.LLM_KEY:
        raise RuntimeError("LLM_API_KEY is empty. See README step 4.")
    r = requests.post(
        f"{config.LLM_URL}/chat/completions",
        headers={"Authorization": f"Bearer {config.LLM_KEY}"},
        json={"model": config.LLM_MODEL, "max_tokens": max_tokens,
              "messages": [
                  {"role": "system", "content": SYSTEM.format(
                      page=config.PAGE_NAME, owner=config.OWNER, lang=config.LANGUAGE)},
                  {"role": "user", "content": user_prompt}]},
        timeout=60)
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"].strip()


def write_post(topic, notes=""):
    return ask(f"Write one Facebook post about: {topic}. {notes}\n"
               "Structure: strong first line, 3-5 short lines of value, a question to the "
               "audience at the end, 3 hashtags. Plain text, emojis allowed.", 700)


def draft_reply(text, kind="comment"):
    return ask(f"A person sent this {kind} to the page:\n\"\"\"{text}\"\"\"\n"
               "Write a short helpful reply (max 3 sentences), or SKIP.", 250)
