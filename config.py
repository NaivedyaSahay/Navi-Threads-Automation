# =============================================
#   config.py — Reads settings from .env file
# =============================================
# This file loads all your secret keys from the .env file
# so the rest of the bot can use them.

import os
from dotenv import load_dotenv

# Load the .env file
load_dotenv()

# --- GROQ AI Settings ---
GROQ_API_KEY   = os.getenv("GROQ_API_KEY")
# groq/compound is the current primary model (llama-3.3-70b-versatile is retired)
GROQ_MODEL     = os.getenv("GROQ_MODEL", "groq/compound")

# --- Threads Settings ---
THREADS_USER_ID      = os.getenv("THREADS_USER_ID")
THREADS_ACCESS_TOKEN = os.getenv("THREADS_ACCESS_TOKEN")

# --- Bot Settings ---
POST_EVERY_MINUTES = int(os.getenv("POST_EVERY_MINUTES", "180"))
DRY_RUN            = os.getenv("DRY_RUN", "True").lower() == "true"

def check_config():
    """Check that all required settings are present. Prints a warning if anything is missing."""
    missing = []
    if not GROQ_API_KEY:
        missing.append("GROQ_API_KEY")
    if not THREADS_USER_ID:
        missing.append("THREADS_USER_ID")
    if not THREADS_ACCESS_TOKEN:
        missing.append("THREADS_ACCESS_TOKEN")

    if missing:
        print(f"❌ Missing settings in .env file: {', '.join(missing)}")
        return False
    return True
