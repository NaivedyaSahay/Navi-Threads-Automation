# =============================================
#   groq_generator.py — AI Quote Generator
# =============================================
# Generates original, high-quality motivational quotes for Threads.
# Uses Groq (primary) with Gemini REST fallback.

import json
import os
import random
import re
import urllib.request
import logging

from groq import Groq
import config

logger = logging.getLogger("groq_generator")

# ── Model Priority List ───────────────────────────────────────────────────────
GROQ_MODELS = [
    config.GROQ_MODEL,      # primary from .env / config (openai/gpt-oss-120b)
    "openai/gpt-oss-120b",
    "qwen/qwen3.8-27b",
    "openai/gpt-oss-20b",
]
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.6-flash")

# ── Quote categories ──────────────────────────────────────────────────────────
CATEGORIES = [
    "motivation",
    "success",
    "mindset",
    "discipline",
    "self-improvement",
    "focus",
    "growth",
    "confidence",
    "stoicism",
    "resilience",
]

# ── Per-category hashtag sets ─────────────────────────────────────────────────
HASHTAGS = {
    "motivation":        "#Motivation #Inspired #DailyMotivation #Navi",
    "success":           "#Success #Goals #Winning #Mindset",
    "mindset":           "#Mindset #GrowthMindset #Thinking #Perspective",
    "discipline":        "#Discipline #Consistency #HardWork #NoExcuses",
    "self-improvement":  "#SelfImprovement #BetterEveryDay #PersonalGrowth #Upgrade",
    "focus":             "#Focus #Productivity #GetThingsDone #DeepWork",
    "growth":            "#Growth #Progress #LevelUp #Evolve",
    "confidence":        "#Confidence #BelieveInYourself #YouGotThis #SelfBelief",
    "stoicism":          "#Stoicism #MarcusAurelius #Stoic #Philosophy",
    "resilience":        "#Resilience #KeepGoing #Grit #Unbreakable",
}

# ── Upgrade prompt for better, more original quotes ───────────────────────────
SYSTEM_PROMPT = """\
You are an expert motivational content creator for Threads (Meta).
Your audience is 18-35 years old and craves authenticity, depth, and originality.

Generate ONE original, powerful quote about the given topic.

Rules:
- The quote must be 1-3 sentences maximum (under 200 characters ideally).
- Be ORIGINAL. Do NOT use famous overused quotes that people have seen 1000 times.
  ("Work hard and never give up" is boring. Be better.)
- Use specific, vivid, concrete imagery or metaphors.
- Make it genuinely thought-provoking — something the reader wants to screenshot.
- Do NOT include any author attribution, quotation marks, or explanation.
- Do NOT add any extra text — ONLY output the raw quote text itself.

Example of GOOD output:
  The gap between who you are and who you want to be is only crossed by daily decisions no one else sees.

Example of BAD output:
  "Success is not final, failure is not fatal." — Winston Churchill
"""

# ── High-quality offline fallbacks ───────────────────────────────────────────
OFFLINE_QUOTES = {
    "motivation": [
        "The days you don't feel like it are the exact days that count the most.",
        "Momentum isn't found — it's built, one decision at a time.",
        "Urgency is a skill. Cultivate it before the clock runs out.",
    ],
    "success": [
        "Success leaves breadcrumbs. Most people walk past them looking for shortcuts.",
        "The goal isn't to be the best. It's to be better than you were yesterday — consistently.",
        "Most people quit in the gap between starting and getting good. Don't be most people.",
    ],
    "mindset": [
        "Your perspective is the lens through which all of reality is filtered. Polish it carefully.",
        "The story you tell yourself about your limitations is the most dangerous fiction you'll ever believe.",
        "Shift how you see a problem and the problem shifts with it.",
    ],
    "discipline": [
        "Discipline is not what you do when you feel like it. It's what you do when you don't.",
        "The gap between who you are and who you want to be is only crossed by daily decisions no one else sees.",
        "Every time you choose short-term comfort over long-term growth, you vote for the version of you that stays stuck.",
    ],
    "self-improvement": [
        "You cannot out-perform the identity you secretly hold about yourself.",
        "Growth is invisible until it's undeniable. Trust the process in the silence.",
        "The compound interest of small daily improvements makes ordinary people extraordinary over time.",
    ],
    "focus": [
        "Attention is your most finite resource. Spend it like it costs everything — because it does.",
        "One meaningful hour beats ten distracted days. Choose depth over volume.",
        "The person who chases two goals at once catches neither.",
    ],
    "growth": [
        "Comfort zones are comfortable because nothing grows inside them.",
        "The version of you from five years ago would be astounded by where you are. Trust the version five years ahead.",
        "You grow in proportion to the size of the challenges you're willing to face.",
    ],
    "confidence": [
        "Confidence isn't the absence of doubt. It's deciding to act in spite of it.",
        "Self-belief is not arrogance — it is the baseline required to attempt anything worth doing.",
        "The most dangerous thing you can do is wait until you feel ready.",
    ],
    "stoicism": [
        "You cannot control the wind, but you can always adjust the sails. That is the whole game.",
        "Amor fati — love your fate, including the parts that broke you into something stronger.",
        "The Stoics were not cold. They were calm. There is a vast and powerful difference.",
    ],
    "resilience": [
        "Rock bottom has built more empires than privilege ever did.",
        "The storm is not your ending. It is your becoming.",
        "Survival is not enough. Become someone the storm was afraid to break.",
    ],
}


def _try_groq(category: str) -> str | None:
    """Try Groq models in priority order."""
    if not config.GROQ_API_KEY:
        return None

    client = Groq(api_key=config.GROQ_API_KEY)
    prompt = f'Generate ONE original, powerful quote about "{category}". Output ONLY the raw quote text with no extra text:'

    for model_name in GROQ_MODELS:
        try:
            logger.info("Calling Groq (%s) for category: %s", model_name, category)
            response = client.chat.completions.create(
                model=model_name,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": prompt},
                ],
                max_tokens=300,
                temperature=0.9,
            )
            quote = response.choices[0].message.content.strip()
            # Clean thinking blocks (complete or truncated)
            quote = re.sub(r"<think>.*?(</think>|$)", "", quote, flags=re.DOTALL).strip()
            if "Thinking Process:" in quote or "<think>" in quote:
                quote = ""
            quote = quote.strip('"').strip("'").strip()
            if quote and 20 < len(quote) < 400:
                logger.info("Groq (%s) quote succeeded.", model_name)
                return quote
        except Exception as exc:
            logger.warning("Groq model %s failed: %s", model_name, exc)

    return None


def _try_gemini(category: str) -> str | None:
    """Fallback to Gemini REST API."""
    gemini_key = os.getenv("GEMINI_API_KEY", "")
    if not gemini_key:
        return None

    prompt = (
        f"{SYSTEM_PROMPT}\n\n"
        f'Generate ONE original, powerful quote about "{category}". Output ONLY the raw quote text:'
    )
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent?key={gemini_key}"
    payload = json.dumps({
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.9, "maxOutputTokens": 300},
    }).encode()

    try:
        req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=20) as resp:
            result = json.loads(resp.read())
            quote = result["candidates"][0]["content"]["parts"][0]["text"].strip()
            quote = re.sub(r"<think>.*?(</think>|$)", "", quote, flags=re.DOTALL).strip()
            if "Thinking Process:" in quote or "<think>" in quote:
                quote = ""
            quote = quote.strip('"').strip("'").strip()
            if quote and 20 < len(quote) < 400:
                logger.info("Gemini fallback quote succeeded.")
                return quote
    except Exception as exc:
        logger.warning("Gemini quote fallback failed: %s", exc)

    return None


def generate_quote(category: str = None) -> dict | None:
    """
    Generate a high-quality motivational quote for Threads.

    Args:
        category: Optional category name. Random if None.

    Returns:
        dict with keys: category, quote, formatted_post
        Returns None if all generation methods fail (extremely rare).
    """
    if not category:
        category = random.choice(CATEGORIES)

    # 1. Try Groq
    quote = _try_groq(category)

    # 2. Try Gemini
    if not quote:
        logger.info("Groq failed, trying Gemini for quote...")
        quote = _try_gemini(category)

    # 3. High-quality offline pool
    if not quote:
        logger.warning("All APIs failed — using offline quote for: %s", category)
        pool = OFFLINE_QUOTES.get(category, OFFLINE_QUOTES["discipline"])
        quote = random.choice(pool)

    hashtags = HASHTAGS.get(category, "#Motivation #Mindset #Navi")
    formatted_post = f"{quote}\n\n{hashtags}"

    # Threads has a strict 500 character limit
    if len(formatted_post) > 490:
        max_q_len = 490 - len(hashtags) - 6
        quote = quote[:max_q_len].rstrip() + "..."
        formatted_post = f"{quote}\n\n{hashtags}"

    return {
        "category":       category,
        "quote":          quote,
        "formatted_post": formatted_post,
    }
