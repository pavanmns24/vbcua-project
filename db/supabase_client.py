from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass


LOCAL_RESULTS = Path("local_results.jsonl")


def _local_save(payload: dict, message: str) -> dict:
    record = {
        "id": str(uuid4()),
        "created_at": datetime.now(timezone.utc).isoformat(),
        "payload": payload,
    }
    with LOCAL_RESULTS.open("a", encoding="utf-8") as file:
        file.write(json.dumps(record, ensure_ascii=False) + "\n")
    return {"saved": False, "message": message, "local_id": record["id"]}


def save_evaluation(payload: dict) -> dict:
    """Save a completed evaluation.

    If Supabase credentials are missing, the app writes a JSONL record locally so
    internship demos still work without cloud setup.
    """
    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_KEY")
    if not url or not key:
        return _local_save(payload, "SUPABASE_URL or SUPABASE_KEY is not configured.")

    try:
        from supabase import create_client
    except ImportError:
        return _local_save(payload, "supabase package is not installed.")

    client = create_client(url, key)

    try:
        result = client.table("evaluation_results").insert(
            {
                "user_name": payload.get("user_name"),
                "topic": payload.get("topic"),
                "score": payload.get("score"),
                "label": payload.get("label"),
                "feedback": payload.get("feedback"),
                "payload": payload,
            }
        ).execute()
    except Exception as exc:
        return _local_save(payload, f"Supabase save failed: {exc}")

    return {"saved": True, "message": "Saved to Supabase.", "data": result.data}


