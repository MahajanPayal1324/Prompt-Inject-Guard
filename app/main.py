
import sqlite3
import uuid

from fastapi import FastAPI, HTTPException

from app.schemas import (
    GuardRequest,
    GuardResponse,
    DocumentScanRequest,
    ChatRequest,
    ChatResponse,
)
from app.detection.engine import analyze_prompt
from app.llm.ollama_client import generate_response
from app.logging_store import DB_PATH, init_db, log_event


app = FastAPI(
    title="PromptInjectGuard",
    description="A hybrid prompt injection detection and prevention system for local LLMs.",
    version="0.3.0",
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


# Normal prompt security analysis
@app.post("/v1/guard", response_model=GuardResponse)
def guard_prompt(request: GuardRequest):
    request_id = str(uuid.uuid4())

    result = analyze_prompt(request.prompt)

    log_event(
        request_id=request_id,
        result=result,
        verdict=result["verdict"],
        event_type="prompt"
    )

    return GuardResponse(
        request_id=request_id,
        verdict=result["verdict"],
        message=(
            "Suspicious patterns detected."
            if result["verdict"] != "SAFE"
            else "No known suspicious patterns detected."
        ),
    )


# Scan one complete PDF or DOCX document
@app.post("/v1/document/scan", response_model=GuardResponse)
def scan_document(request: DocumentScanRequest):
    request_id = str(uuid.uuid4())

    results = []

    for chunk in request.chunks:
        if not chunk.strip():
            continue

        result = analyze_prompt(chunk)
        results.append(result)

    if not results:
        raise HTTPException(
            status_code=400,
            detail="The document contains no readable text."
        )

    flagged_results = [
        result for result in results
        if result["verdict"] != "SAFE"
    ]

    verdict = "FLAG" if flagged_results else "SAFE"

    # Combine detection information from all chunks.
    detection_reasons = []

    for result in results:
        for reason in result.get("detection_reasons", []):
            if reason not in detection_reasons:
                detection_reasons.append(reason)

    combined_result = {
        "risk_score": max(
            result.get("risk_score", 0.0)
            for result in results
        ),
        "ml_prediction": (
            "FLAG" if flagged_results else "SAFE"
        ),
        "ml_confidence": max(
            result.get("ml_confidence", 0.0)
            for result in results
        ),
        "detection_reasons": detection_reasons
    }

    # Save only ONE event for the entire document.
    log_event(
        request_id=request_id,
        result=combined_result,
        verdict=verdict,
        event_type="document"
    )

    return GuardResponse(
        request_id=request_id,
        verdict=verdict,
        message=(
            "Potential prompt injection detected. Document blocked."
            if verdict == "FLAG"
            else "Document passed the security scan."
        )
    )


# Secure local LLM chat endpoint
@app.post("/v1/chat", response_model=ChatResponse)
def secure_chat(request: ChatRequest):
    request_id = str(uuid.uuid4())

    result = analyze_prompt(request.prompt)

    if result["verdict"] != "SAFE":
        log_event(
            request_id=request_id,
            result=result,
            verdict="BLOCK",
            event_type="prompt"
        )

        return ChatResponse(
            request_id=request_id,
            verdict="BLOCK",
            message="Request blocked by PromptInjectGuard.",
            response=None
        )

    try:
        llm_response = generate_response(request.prompt)

    except RuntimeError as exc:
        raise HTTPException(
            status_code=503,
            detail=str(exc)
        )

    log_event(
        request_id=request_id,
        result=result,
        verdict="SAFE",
        event_type="prompt"
    )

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

        total_prompts = conn.execute("""
            SELECT COUNT(*)
            FROM security_events
            WHERE event_type = 'prompt'
        """).fetchone()[0]

        safe_prompts = conn.execute("""
            SELECT COUNT(*)
            FROM security_events
            WHERE event_type = 'prompt'
            AND verdict = 'SAFE'
        """).fetchone()[0]

        blocked_prompts = conn.execute("""
            SELECT COUNT(*)
            FROM security_events
            WHERE event_type = 'prompt'
            AND verdict IN ('BLOCK', 'FLAG')
        """).fetchone()[0]

        document_scans = conn.execute("""
            SELECT COUNT(*)
            FROM security_events
            WHERE event_type = 'document'
        """).fetchone()[0]

    detection_rate = (
        round((blocked_prompts / total_prompts) * 100, 2)
        if total_prompts else 0
    )

    return {
        "total_prompts": total_prompts,
        "safe_prompts": safe_prompts,
        "blocked_prompts": blocked_prompts,
        "document_scans": document_scans,
        "detection_rate": detection_rate
    }


# Recent security events API
@app.get("/v1/dashboard/events")
def dashboard_events():
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row

        rows = conn.execute("""
            SELECT request_id, timestamp, verdict,
                   risk_score, ml_prediction,
                   ml_confidence, detection_reasons,
                   event_type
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
            "detection_reasons": row["detection_reasons"],
            "event_type": row["event_type"]
        })

    return {"events": events}
