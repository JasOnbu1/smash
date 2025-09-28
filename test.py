#!/usr/bin/env python3
"""
1.  Generate a realistic PostHog tracking cookie
2.  Attach it to an HTTP session
3.  Call  https://smash.goneural.ai/api/auth/session
4.  Print response JSON + any cookies the server sends back
"""

import uuid
import time
import random
import json
import urllib.parse
import requests


# ---------------------------------------------------------------------
# STEP 1 – build the PostHog cookie value
# ---------------------------------------------------------------------

PROJECT_COOKIE = "ph_phc_J9srZzyuSujwAVqs5BcB1WQtToIsGloClAAlQPZH9QQ_posthog"

def make_posthog_cookie() -> str:
    """
    Return a URL-encoded JSON string suitable for the ph_phc_*_posthog cookie.
    last_ts = start_ts + (10-150 ms) so the gap looks legitimate.
    """
    start_ts = int(time.time() * 1000)
    last_ts  = start_ts + random.randint(10, 150)  # ±0.01 s difference

    cookie_obj = {
        "distinct_id": str(uuid.uuid4()),           # e.g. 0197b2c3-…
        "$sesid": [
            last_ts,                                # last activity
            str(uuid.uuid4()),                      # session-id UUID
            start_ts                                # session start
        ],
        "$initial_person_info": {
            "r": "$direct",
            "u": "https://smash.goneural.ai/"
        }
    }

    # Compact JSON → URL-encode so it matches the browser’s cookie value
    return urllib.parse.quote(json.dumps(cookie_obj, separators=(",", ":")))


# ---------------------------------------------------------------------
# STEP 2 – prepare a session with headers & cookie
# ---------------------------------------------------------------------

sess = requests.Session()

sess.cookies.set(
    name   = PROJECT_COOKIE,
    value  = make_posthog_cookie(),
    domain = "smash.goneural.ai",
    path   = "/"
)

COMMON_HEADERS = {
    "Accept": "*/*",
    "Accept-Language": "en-US,en;q=0.9",
    "Content-Type": "application/json",
    "Referer": "https://smash.goneural.ai/",
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/137.0.0.0 Safari/537.36"
    ),
    "Sec-Fetch-Dest": "empty",
    "Sec-Fetch-Mode": "cors",
    "Sec-Fetch-Site": "same-origin",
    "sec-ch-ua": "\"Google Chrome\";v=\"137\", \"Chromium\";v=\"137\", \"Not/A)Brand\";v=\"24\"",
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": "\"Windows\"",
}

# ---------------------------------------------------------------------
# STEP 3 – request the session endpoint
# ---------------------------------------------------------------------

url = "https://smash.goneural.ai/api/auth/session"
resp = sess.get(url, headers=COMMON_HEADERS)

# ---------------------------------------------------------------------
# STEP 4 – show what we got back
# ---------------------------------------------------------------------

print("HTTP", resp.status_code)
print("\n=== JSON ===")
print(resp.text)

print("\n=== Cookies set by the server ===")
for c in resp.cookies:
    print(f"{c.name} = {c.value}")

# The complete Set-Cookie header (if you prefer raw):
print("\n=== Raw Set-Cookie Header ===")
print(resp.headers.get("set-cookie"))
