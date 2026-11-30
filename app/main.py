
import sqlite3
import uuid

from fastapi import FastAPI, HTTPException
from app.schemas import GuardRequest, GuardResponse, ChatRequest, ChatResponse
from app.detection.engine import analyze_prompt
from app.llm.ollama_client import generate_response
from app.logging_store import DB_PATH, init_db, log_event


app = FastAPI(
    title="PromptInjectGuard",
    description="A hybrid prompt injection detection and prevention system for local LLMs.",
    version="0.2.0",
)


@app.on_event("startup")
def startup():
    init_db()


@app.get("/")
def home():
    return {
        "message": "PromptInjectGuard API is running.",
        "status": "Active"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


# Security analysis endpoint
@app.post("/v1/guard", response_model=GuardResponse)
def guard_prompt(request: GuardRequest):
    request_id = str(uuid.uuid4())

    result = analyze_prompt(request.prompt)

    log_event(
        request_id=request_id,
        result=result,
        verdict=result["verdict"]
    )

    return GuardResponse(
        request_id=request_id,
        verdict=result["verdict"],
        message=(
            "Suspicious patterns detected."
            if result["verdict"] == "FLAG"
            else "No known suspicious patterns detected."
        ),
    )


# Secure local LLM chat endpoint
@app.post("/v1/chat", response_model=ChatResponse)
def secure_chat(request: ChatRequest):
    request_id = str(uuid.uuid4())

    # Step 1: Analyze prompt
    result = analyze_prompt(request.prompt)

    # Step 2: Block suspicious prompt
    if result["verdict"] != "SAFE":
        log_event(
            request_id=request_id,
            result=result,
            verdict="BLOCK"
        )

        return ChatResponse(
            request_id=request_id,
            verdict="BLOCK",
            message="Request blocked by PromptInjectGuard.",
            response=None
        )

    # Step 3: Safe prompt goes to local LLM
    try:
        llm_response = generate_response(request.prompt)

    except RuntimeError as exc:
        raise HTTPException(
            status_code=503,
            detail=str(exc)
        )

    # Step 4: Log successful safe request
    log_event(
        request_id=request_id,
        result=result,
        verdict="SAFE"
    )

    # Step 5: Return LLM response
    return ChatResponse(
        request_id=request_id,
        verdict="SAFE",
        message="Prompt passed security checks.",
        response=llm_response
    )


# Dashboard statistics API
@app.get("/v1/dashboard/stats")
def dashboard_stats():
    with sqlite3.connect(DB_PATH) as conn:
        total = conn.execute(
            "SELECT COUNT(*) FROM security_events"
        ).fetchone()[0]

        safe = conn.execute(
            "SELECT COUNT(*) FROM security_events WHERE verdict = 'SAFE'"
        ).fetchone()[0]

        blocked = conn.execute(
            "SELECT COUNT(*) FROM security_events WHERE verdict = 'BLOCK'"
        ).fetchone()[0]

    attack_rate = round((blocked / total) * 100, 2) if total else 0

    return {
        "total_requests": total,
        "safe_requests": safe,
        "blocked_requests": blocked,
        "attack_rate": attack_rate
    }


# Recent security events API
@app.get("/v1/dashboard/events")
def dashboard_events():
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row

        rows = conn.execute("""
            SELECT request_id, timestamp, verdict,
                   risk_score, ml_prediction,
                   ml_confidence, detection_reasons
            FROM security_events
            ORDER BY id DESC
            LIMIT 20
        """).fetchall()

    events = []

    for row in rows:
        events.append({
            "request_id": row["request_id"],
            "timestamp": row["timestamp"],
            "verdict": row["verdict"],
            "risk_score": row["risk_score"],
            "ml_prediction": row["ml_prediction"],
            "ml_confidence": row["ml_confidence"],
            "detection_reasons": row["detection_reasons"]
        })

    return {"events": events}
