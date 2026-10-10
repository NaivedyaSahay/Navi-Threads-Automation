# =============================================
#   threads_poster.py — Posts to Threads
# =============================================
# This file handles publishing text posts to your Threads account
# using the official Meta Threads API.

import time
import requests
import config

# The base URL for the Threads API
API_BASE = "https://graph.threads.net/v1.0"


def post_to_threads(text):
    """
    Post a text message to Threads.

    This is a 2-step process (required by Meta):
      Step 1 — Create a "media container" (prepares the post)
      Step 1.5 — Poll container status until FINISHED (Meta processes asynchronously)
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
    create_data = {
        "media_type"   : "TEXT",
        "text"         : text,
        "access_token" : token,
    }

    create_response = requests.post(create_url, data=create_data)

    if create_response.status_code != 200:
        error_msg = create_response.json().get("error", {}).get("message", create_response.text)
        print(f"  ❌ Failed to create container: {error_msg}")
        return {"success": False, "error": error_msg}

    container_id = create_response.json().get("id")
    print(f"  ✅ Container created! ID: {container_id}")

    # ── STEP 1.5: Poll container status until FINISHED ──────────────────────
    print("  ⏳ Checking container readiness...")
    status_url = f"{API_BASE}/{container_id}"
    ready = False

    for attempt in range(1, 11):
        time.sleep(2)  # wait 2 seconds between checks
        try:
            status_resp = requests.get(
                status_url,
                params={"fields": "status,error_message", "access_token": token},
                timeout=10,
            )
            if status_resp.ok:
                body = status_resp.json()
                st = body.get("status")
                print(f"     Container status (poll {attempt}/10): {st}")
                if st == "FINISHED":
                    ready = True
                    break
                elif st == "ERROR":
                    err_msg = body.get("error_message", "Unknown container error")
                    print(f"  ❌ Container processing failed: {err_msg}")
                    return {"success": False, "error": err_msg}
            else:
                print(f"     Status check returned HTTP {status_resp.status_code}")
        except Exception as exc:
            print(f"     Status check warning: {exc}")

    if not ready:
        print("  ⚠️ Container not marked FINISHED yet; will attempt publish with retries...")

    # ── STEP 2: Publish the media container with retries ────────────────────
    print("  📤 Step 2: Publishing post...")

    publish_url = f"{API_BASE}/{user_id}/threads_publish"
    publish_data = {
        "creation_id"  : container_id,
        "access_token" : token,
    }

    last_error = "Unknown error"
    for pub_attempt in range(1, 6):
        publish_response = requests.post(publish_url, data=publish_data)

        if publish_response.status_code == 200:
            post_id = publish_response.json().get("id")
            print(f"  ✅ Post published! Threads Post ID: {post_id}")
            return {"success": True, "post_id": post_id}

        last_error = publish_response.json().get("error", {}).get("message", publish_response.text)
        print(f"  ⚠️ Publish attempt {pub_attempt}/5 failed: {last_error}")
        if pub_attempt < 5:
            time.sleep(3)  # Wait before retrying publish

    print(f"  ❌ Failed to publish after retries: {last_error}")
    return {"success": False, "error": last_error}
