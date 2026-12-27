
import sqlite3
import json
from pathlib import Path
from datetime import datetime, timezone

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DB_PATH = PROJECT_ROOT / "data" / "security_logs.db"


def init_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS security_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                request_id TEXT UNIQUE,
                timestamp TEXT NOT NULL,
                verdict TEXT NOT NULL,
                risk_score REAL,
                ml_prediction TEXT,
                ml_confidence REAL,
                detection_reasons TEXT,
                event_type TEXT NOT NULL DEFAULT 'legacy'
            )
        """)

        # Safely migrate existing databases.
        columns = {
            row[1]
            for row in conn.execute(
                "PRAGMA table_info(security_events)"
            ).fetchall()
        }

        if "event_type" not in columns:
            conn.execute("""
                ALTER TABLE security_events
                ADD COLUMN event_type TEXT NOT NULL DEFAULT 'legacy'
            """)

        conn.commit()


def log_event(
    request_id: str,
    result: dict,
    verdict: str,
    event_type: str = "prompt"
):
    if event_type not in {"prompt", "document"}:
        raise ValueError("event_type must be 'prompt' or 'document'.")

    init_db()

    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            INSERT OR REPLACE INTO security_events (
                request_id,
                timestamp,
                verdict,
                risk_score,
                ml_prediction,
                ml_confidence,
                detection_reasons,
                event_type
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            request_id,
            datetime.now(timezone.utc).isoformat(),
            verdict,
            result.get("risk_score", 0.0),
            result.get("ml_prediction", "UNKNOWN"),
            result.get("ml_confidence", 0.0),
            json.dumps(result.get("detection_reasons", [])),
            event_type
        ))

        conn.commit()
