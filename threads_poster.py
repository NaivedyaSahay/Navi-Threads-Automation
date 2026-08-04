# =============================================
#   threads_poster.py — Posts to Threads
# =============================================
# This file handles publishing text posts to your Threads account
# using the official Meta Threads API.

import requests
import config

# The base URL for the Threads API
API_BASE = "https://graph.threads.net"


def post_to_threads(text):
    """
    Post a text message to Threads.

    This is a 2-step process (required by Meta):
      Step 1 — Create a "media container" (prepares the post)
      Step 2 — Publish the container (actually posts it)

    Args:
        text: The text content to post.

    Returns:
        A dict: { "success": True/False, "post_id": "...", "error": "..." }
    """

    user_id = config.THREADS_USER_ID
    token   = config.THREADS_ACCESS_TOKEN

    # ── STEP 1: Create the media container ──────────────────────────────────
    print("  📦 Step 1: Creating post container...")

    create_url = f"{API_BASE}/{user_id}/threads"
    create_params = {
        "media_type"   : "TEXT",
        "text"         : text,
        "access_token" : token,
    }

    create_response = requests.post(create_url, params=create_params)

    if create_response.status_code != 200:
        error_msg = create_response.json().get("error", {}).get("message", create_response.text)
        print(f"  ❌ Failed to create container: {error_msg}")
        return {"success": False, "error": error_msg}

    container_id = create_response.json().get("id")
    print(f"  ✅ Container created! ID: {container_id}")

    # ── STEP 2: Publish the media container ─────────────────────────────────
    print("  📤 Step 2: Publishing post...")

    publish_url = f"{API_BASE}/{user_id}/threads_publish"
    publish_params = {
        "creation_id"  : container_id,
        "access_token" : token,
    }

    publish_response = requests.post(publish_url, params=publish_params)

    if publish_response.status_code != 200:
        error_msg = publish_response.json().get("error", {}).get("message", publish_response.text)
        print(f"  ❌ Failed to publish: {error_msg}")
        return {"success": False, "error": error_msg}

    post_id = publish_response.json().get("id")
    print(f"  ✅ Post published! Threads Post ID: {post_id}")

    return {"success": True, "post_id": post_id}
