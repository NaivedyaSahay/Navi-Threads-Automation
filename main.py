# =============================================
#   main.py - The Main Bot Entry Point
# =============================================
# Run this file to control your bot!
import sys, io
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
#
# Commands:
#   python main.py test      → Generate a quote and PREVIEW it (no posting)
#   python main.py post      → Generate a quote and POST it to Threads NOW
#   python main.py schedule  → Start the bot (posts automatically every X hours)

import sys
import time
import schedule as schedule_lib
from datetime import datetime

import config
from groq_generator import generate_quote
from threads_poster import post_to_threads


def show_banner():
    """Print a nice banner when the bot starts."""
    print()
    print("==========================================")
    print("       NAVI THREADS BOT                  ")
    print("   Auto-Poster for @learnwithnavi        ")
    print("==========================================")
    print()


def run_test(category=None):
    """
    TEST MODE — Generate a quote and preview it WITHOUT posting.
    Safe to run as many times as you want!
    """
    print("🧪 TEST MODE — Generating a quote preview (NOT posting)...")
    print()

    quote_data = generate_quote(category)

    if not quote_data:
        print("❌ Failed to generate quote. Check your GROQ_API_KEY in .env")
        return

    print("─" * 45)
    print(f"📂 Category : {quote_data['category']}")
    print()
    print("📝 Your post will look like this:")
    print()
    print(quote_data['formatted_post'])
    print()
    print("─" * 45)
    print("✅ Test complete! Run 'python main.py post' to actually post this.")
    print()


def run_post(category=None):
    """
    POST MODE — Generate a quote and post it to Threads RIGHT NOW.
    """
    print("⚡ Generating and posting to Threads...")
    print()

    # Step 1: Generate the quote
    quote_data = generate_quote(category)

    if not quote_data:
        print("❌ Failed to generate quote. Check your GROQ_API_KEY in .env")
        return

    print(f"📂 Category : {quote_data['category']}")
    print(f"💬 Quote    : {quote_data['quote'][:80]}...")
    print()

    # Step 2: Check if we're in dry run mode
    if config.DRY_RUN:
        print("⚠️  DRY RUN is ON in your .env file (DRY_RUN=True)")
        print("   Change it to DRY_RUN=False to actually post!")
        print()
        print("📝 Would have posted:")
        print(quote_data['formatted_post'])
        return

    # Step 3: Post to Threads
    result = post_to_threads(quote_data['formatted_post'])

    if result['success']:
        print(f"🎉 Successfully posted to Threads!")
        print(f"   Post ID: {result['post_id']}")
    else:
        print(f"❌ Failed to post: {result['error']}")
        sys.exit(1)  # Tell GitHub Actions this run FAILED
    print()


def run_schedule():
    """
    SCHEDULE MODE — Runs the bot automatically every X minutes.
    Keeps running until you press Ctrl+C.
    """
    interval = config.POST_EVERY_MINUTES

    print(f"⏰ SCHEDULE MODE — Posting every {interval} minutes")
    print(f"   DRY_RUN is {'ON (not actually posting)' if config.DRY_RUN else 'OFF (posting for real!)'}")
    print("   Press Ctrl+C to stop the bot.")
    print()

    # Run once immediately when starting
    print(f"[{datetime.now().strftime('%H:%M:%S')}] Running first post now...")
    run_post()

    # Then schedule it to repeat
    schedule_lib.every(interval).minutes.do(run_post)

    # Keep the bot running
    while True:
        schedule_lib.run_pending()
        time.sleep(30)  # Check every 30 seconds


# ── MAIN ENTRY POINT ─────────────────────────────────────────────────────────

if __name__ == "__main__":
    show_banner()

    # Check that all settings are loaded correctly
    if not config.check_config():
        print("Please fix your .env file and try again.")
        sys.exit(1)

    # Read the command from the terminal
    command = sys.argv[1] if len(sys.argv) > 1 else "test"

    if command == "test":
        run_test()

    elif command == "post":
        run_post()

    elif command == "schedule":
        run_schedule()

    else:
        print(f"❓ Unknown command: '{command}'")
        print()
        print("Available commands:")
        print("  python main.py test      → Preview a quote (safe, no posting)")
        print("  python main.py post      → Post one quote to Threads now")
        print("  python main.py schedule  → Run the bot automatically")
        print()
