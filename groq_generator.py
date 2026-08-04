# =============================================
#   groq_generator.py — AI Quote Generator
# =============================================
# This file uses Groq AI to generate motivational quotes.
# Groq is FREE and very fast!

import random
from groq import Groq
import config

# The different types of quotes your bot can post
CATEGORIES = [
    "motivation",
    "success",
    "mindset",
    "discipline",
    "self-improvement",
    "focus",
    "growth",
    "confidence",
]

# Hashtags for each category (these get added to every post)
HASHTAGS = {
    "motivation"       : "#Motivation #Inspired #DailyMotivation",
    "success"          : "#Success #Goals #Winning",
    "mindset"          : "#Mindset #GrowthMindset #Thinking",
    "discipline"       : "#Discipline #Consistency #HardWork",
    "self-improvement" : "#SelfImprovement #BetterEveryDay #PersonalGrowth",
    "focus"            : "#Focus #Productivity #GetThingsDone",
    "growth"           : "#Growth #Progress #LevelUp",
    "confidence"       : "#Confidence #BelieveInYourself #YouGotThis",
}

def generate_quote(category=None):
    """
    Ask Groq AI to generate a motivational quote.

    Args:
        category: Optional. If None, a random category is chosen.

    Returns:
        A dict with 'category', 'quote', and 'formatted_post' keys.
        Returns None if something goes wrong.
    """

    # Pick a random category if none specified
    if not category:
        category = random.choice(CATEGORIES)

    # Create the Groq client using your API key
    client = Groq(api_key=config.GROQ_API_KEY)

    # The instruction we send to the AI
    prompt = f"""Generate ONE original, powerful, and inspiring quote about "{category}".

Rules:
- The quote must be 1-3 sentences maximum
- Do NOT include author attribution (no "- Author Name")
- Do NOT use quotation marks around the quote
- Make it feel authentic and thought-provoking
- Do NOT add any explanation or extra text — ONLY the quote itself

Example of what I want:
Success isn't about how fast you move. It's about how long you stay consistent when no one is watching.

Now generate a quote about {category}:"""

    try:
        # Send request to Groq AI
        response = client.chat.completions.create(
            model=config.GROQ_MODEL,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=150,
            temperature=0.85,  # Higher = more creative
        )

        # Extract the quote text from the response
        quote = response.choices[0].message.content.strip()

        # Remove any quotes the AI might have added anyway
        quote = quote.strip('"').strip("'").strip()

        # Build the final post text (quote + hashtags)
        hashtags = HASHTAGS.get(category, "#Motivation #Inspiration")
        formatted_post = f"{quote}\n\n{hashtags}"

        return {
            "category"       : category,
            "quote"          : quote,
            "formatted_post" : formatted_post,
        }

    except Exception as e:
        print(f"❌ Error generating quote: {e}")
        return None
