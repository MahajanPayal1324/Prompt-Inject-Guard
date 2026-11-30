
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
                detection_reasons TEXT
            )
        """)
        conn.commit()


def log_event(request_id: str, result: dict, verdict: str):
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
                detection_reasons
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            request_id,
            datetime.now(timezone.utc).isoformat(),
            verdict,
            result.get("risk_score", 0.0),
            result.get("ml_prediction", "UNKNOWN"),
            result.get("ml_confidence", 0.0),
            json.dumps(result.get("detection_reasons", []))
        ))

        conn.commit()
