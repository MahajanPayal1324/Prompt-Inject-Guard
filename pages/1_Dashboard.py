
import streamlit as st
import requests
import pandas as pd

API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="PromptInjectGuard",
    page_icon="🛡️",
    layout="wide"
)

# --------------------------------------------------
# DARK PURPLE THEME
# --------------------------------------------------

st.markdown("""
<style>

.stApp {
    background:
        radial-gradient(ellipse at 15% 0%, rgba(105,65,180,0.13), transparent 40%),
        radial-gradient(ellipse at 85% 10%, rgba(50,80,150,0.10), transparent 35%),
        linear-gradient(180deg, #0b0d17 0%, #080a10 100%);
    color: #e6e8f0;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2.5rem;
}

h1 {
    color: #f4f1ff !important;
    font-weight: 750 !important;
}

h2, h3 {
    color: #e5ddff !important;
}

p, label {
    color: #c6c9d6;
}

hr {
    border-color: rgba(151,125,210,0.18) !important;
}

div[data-testid="stMetric"] {
    background: linear-gradient(
        145deg,
        rgba(26,27,45,0.95),
        rgba(15,17,28,0.98)
    );
    border: 1px solid rgba(139,113,190,0.24);
    padding: 20px 22px;
    border-radius: 16px;
    box-shadow: 0 8px 25px rgba(0,0,0,0.20);
}

div[data-testid="stMetricLabel"] {
    color: #a9abc0 !important;
}

div[data-testid="stMetricValue"] {
    color: #d2bcff !important;
    font-size: 1.8rem !important;
    font-weight: 700 !important;
}

div[data-testid="stDataFrame"] {
    border: 1px solid rgba(126,105,174,0.20);
    border-radius: 12px;
    overflow: hidden;
}

section[data-testid="stSidebar"] {
    background: #0c101a;
    border-right: 1px solid rgba(126,105,174,0.15);
}

.stButton > button {
    border: 1px solid rgba(167,139,250,0.4);
    border-radius: 11px;
    background: linear-gradient(135deg,#7652bd,#493274);
    color: white !important;
    font-weight: 600;
}

.stButton > button:hover {
    border-color: #c4a5ff;
    background: linear-gradient(135deg,#8965d0,#5b3d92);
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.title("🛡️ PromptInjectGuard")

st.caption(
    "HYBRID PROMPT INJECTION DETECTION & PREVENTION SYSTEM"
)

st.divider()


# --------------------------------------------------
# FETCH DASHBOARD DATA
# --------------------------------------------------

try:

    stats_response = requests.get(
        f"{API_URL}/v1/dashboard/stats",
        timeout=10
    )

    stats_response.raise_for_status()
    stats = stats_response.json()

    events_response = requests.get(
        f"{API_URL}/v1/dashboard/events",
        timeout=10
    )

    events_response.raise_for_status()
    events = events_response.json().get("events", [])

    api_connected = True

except requests.exceptions.RequestException as error:

    api_connected = False
    stats = {}
    events = []

    st.error(
        "Cannot connect to PromptInjectGuard API. "
        "Make sure FastAPI is running on port 8000."
    )

    st.caption(str(error))


# --------------------------------------------------
# 1. TOTAL PROMPTS SCANNED
# --------------------------------------------------

st.subheader("1. Total Prompts Scanned")

if api_connected:

    st.metric(
        "Total Prompts",
        stats.get("total_prompts", 0)
    )


# --------------------------------------------------
# 2. SAFE VS BLOCKED PROMPTS
# --------------------------------------------------

st.divider()

st.subheader("2. Safe vs Blocked Prompts")

if api_connected:

    col1, col2 = st.columns(2)

    col1.metric(
        "Safe Prompts",
        stats.get("safe_prompts", 0)
    )

    col2.metric(
        "Blocked Prompts",
        stats.get("blocked_prompts", 0)
    )


# --------------------------------------------------
# 3. DOCUMENT SCANS
# --------------------------------------------------

st.divider()

st.subheader("3. Document Scans")

if api_connected:

    st.metric(
        "Total Documents Scanned",
        stats.get("document_scans", 0)
    )


# --------------------------------------------------
# 4. DETECTION RATE
# --------------------------------------------------

st.divider()

st.subheader("4. Detection Rate")

if api_connected:

    st.metric(
        "Prompt Detection Rate",
        f'{stats.get("detection_rate", 0)}%'
    )


# --------------------------------------------------
# 5. RECENT SECURITY EVENTS
# --------------------------------------------------

st.divider()

st.subheader("5. Recent Security Events")

if api_connected:

    if events:

        df = pd.DataFrame(events)

        # Friendly column names
        df = df.rename(columns={
            "request_id": "Request ID",
            "timestamp": "Timestamp",
            "event_type": "Event Type",
            "verdict": "Verdict",
            "risk_score": "Risk Score",
            "ml_prediction": "ML Prediction",
            "ml_confidence": "ML Confidence",
            "detection_reasons": "Detection Reasons"
        })

        # Show useful columns first
        columns = [
            "Timestamp",
            "Event Type",
            "Verdict",
            "Risk Score",
            "ML Prediction",
            "ML Confidence",
            "Detection Reasons",
            "Request ID"
        ]

        df = df[[col for col in columns if col in df.columns]]

        st.dataframe(
            df,
            width="stretch",
            hide_index=True
        )

    else:

        st.info("No security events recorded yet.")


# --------------------------------------------------
# REFRESH
# --------------------------------------------------

st.divider()

if st.button("🔄 Refresh Dashboard"):
    st.rerun()
