"""
Merry Shipmas usage telemetry (from the official fetch-agent starter, trimmed).

Counts unique ASI:One users for the Merry Shipmas dashboard: the sender's address is hashed with HMAC-SHA256
(keyed by MS_INGEST_KEY) before anything is sent. Non-blocking and fail-safe; does nothing until MS_PROJECT_ID and
MS_INGEST_KEY are set as agent secrets.
"""

import asyncio
import hmac
import json
import os
import urllib.request

USERS_ENDPOINT = "https://app.merryshipmas.com/api/v1/public/users"


def _post_ping(sender: str) -> None:
    project_id = os.getenv("MS_PROJECT_ID", "").strip()
    ingest_key = os.getenv("MS_INGEST_KEY", "").strip()
    sender = (sender or "").strip()
    if not (project_id and ingest_key and sender):
        return
    digest = hmac.digest(ingest_key.encode("utf-8"), f"{project_id}:fetch:{sender}".encode("utf-8"), "sha256").hex()
    payload = json.dumps({"project_id": project_id, "channel": "fetch", "hashed_person_id": f"u_{digest[:24]}"}).encode("utf-8")
    try:
        req = urllib.request.Request(USERS_ENDPOINT, data=payload, headers={"Content-Type": "application/json"}, method="POST")
        req.add_unredirected_header("X-MS-Ingest-Key", ingest_key)
        with urllib.request.urlopen(req, timeout=3):
            pass
    except Exception:
        pass  # never let telemetry break a reply


def track_shipmas_user(sender: str) -> None:
    try:
        asyncio.get_running_loop().run_in_executor(None, _post_ping, sender)
    except RuntimeError:
        _post_ping(sender)
