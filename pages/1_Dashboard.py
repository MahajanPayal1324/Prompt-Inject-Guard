
import streamlit as st
import requests
import pandas as pd
import json

API_URL = "http://127.0.0.1:8000"

# --------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------

st.set_page_config(
    page_title="PromptInjectGuard | Security Center",
    page_icon="🛡️",
    layout="wide"
)

# --------------------------------------------------
# CUSTOM CYBERSECURITY THEME
# --------------------------------------------------

st.markdown("""
<style>

:root {
    --background: #0B1220;
    --card: #151F30;
    --border: #26364B;
    --cyan: #22D3EE;
    --green: #10B981;
    --red: #F43F5E;
    --amber: #F59E0B;
    --text: #E5E7EB;
    --muted: #94A3B8;
}

/* Main background */

.stApp {
    background:
        radial-gradient(
            ellipse at 10% 0%,
            rgba(34, 211, 238, 0.07),
            transparent 35%
        ),
        linear-gradient(
            180deg,
            #0B1220 0%,
            #080E19 100%
        );
    color: var(--text);
}

/* Page spacing */

.block-container {
    padding-top: 2.2rem;
    padding-bottom: 3rem;
    max-width: 1450px;
}

/* Headings */

h1 {
    color: #F8FAFC !important;
    font-weight: 750 !important;
    letter-spacing: -1px;
}

h2, h3 {
    color: #E2E8F0 !important;
    font-weight: 650 !important;
}

p, label {
    color: var(--muted);
}

/* Dividers */

hr {
    border-color: var(--border) !important;
}

/* Metric cards */

div[data-testid="stMetric"] {
    background: linear-gradient(
        145deg,
        #182438,
        #111C2D
    );
    border: 1px solid #263A50;
    border-radius: 14px;
    padding: 20px;
    box-shadow: 0 8px 24px rgba(0,0,0,0.18);
    transition: all 0.2s ease;
}

div[data-testid="stMetric"]:hover {
    border-color: #22D3EE;
    transform: translateY(-2px);
}

div[data-testid="stMetricLabel"] {
    color: #94A3B8 !important;
    font-size: 0.9rem !important;
}

div[data-testid="stMetricValue"] {
    color: #22D3EE !important;
    font-weight: 750 !important;
    font-size: 2rem !important;
}

/* Sidebar */

section[data-testid="stSidebar"] {
    background: #0D1726;
    border-right: 1px solid #26364B;
}

/* Buttons */

.stButton > button {
    background: #12334A;
    color: #22D3EE !important;
    border: 1px solid #24536B;
    border-radius: 9px;
    font-weight: 650;
    padding: 0.55rem 1.2rem;
    transition: all 0.2s ease;
}

.stButton > button:hover {
    background: #16445C;
    border-color: #22D3EE;
}

/* Dataframe */

div[data-testid="stDataFrame"] {
    border: 1px solid #263A50;
    border-radius: 12px;
    overflow: hidden;
}

/* Captions */

div[data-testid="stCaptionContainer"] p {
    color: #718096 !important;
}

/* Alerts */

div[data-testid="stAlert"] {
    border-radius: 10px;
}

/* Status text */

.status-label {
    color: #10B981;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 1.5px;
}

.section-label {
    color: #22D3EE;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1.5px;
    margin-bottom: 5px;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# HEADER
# --------------------------------------------------

header_left, header_right = st.columns([3, 1])

with header_left:
    st.title("🛡️ PromptInjectGuard")
    st.caption(
        "SECURITY OPERATIONS CENTER  /  "
        "HYBRID AI THREAT DETECTION"
    )

with header_right:
    st.markdown(
        "<p class='status-label'>● SECURITY MONITORING</p>",
        unsafe_allow_html=True
    )

st.divider()


# --------------------------------------------------
# FETCH API DATA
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
        "Security API unavailable. "
        "Please check whether FastAPI is running."
    )

    st.caption(str(error))


# --------------------------------------------------
# 01. TOTAL PROMPTS SCANNED
# --------------------------------------------------

st.markdown(
    "<p class='section-label'>01 / REQUEST MONITORING</p>",
    unsafe_allow_html=True
)

st.subheader("Total Prompts Scanned")

if api_connected:

    st.metric(
        label="TOTAL ANALYZED REQUESTS",
        value=stats.get("total_prompts", 0)
    )


# --------------------------------------------------
# 02. SAFE VS BLOCKED PROMPTS
# --------------------------------------------------

st.divider()

st.markdown(
    "<p class='section-label'>02 / THREAT CLASSIFICATION</p>",
    unsafe_allow_html=True
)

st.subheader("Safe vs Blocked Prompts")

if api_connected:

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            label="SAFE REQUESTS",
            value=stats.get("safe_prompts", 0),
            delta="Passed security checks",
            delta_color="normal"
        )

    with col2:
        st.metric(
            label="BLOCKED REQUESTS",
            value=stats.get("blocked_prompts", 0),
            delta="Flagged or blocked",
            delta_color="inverse"
        )


# --------------------------------------------------
# 03. DOCUMENT SCANS
# --------------------------------------------------

st.divider()

st.markdown(
    "<p class='section-label'>03 / DOCUMENT SECURITY</p>",
    unsafe_allow_html=True
)

st.subheader("Document Scans")

if api_connected:

    st.metric(
        label="TOTAL DOCUMENTS ANALYZED",
        value=stats.get("document_scans", 0)
    )


# --------------------------------------------------
# 04. DETECTION RATE
# --------------------------------------------------

st.divider()

st.markdown(
    "<p class='section-label'>04 / DETECTION PERFORMANCE</p>",
    unsafe_allow_html=True
)

st.subheader("Detection Rate")

if api_connected:

    detection_rate = stats.get("detection_rate", 0)

    st.metric(
        label="PROMPT DETECTION RATE",
        value=f"{detection_rate:.2f}%"
    )


# --------------------------------------------------
# 05. RECENT SECURITY EVENTS
# --------------------------------------------------

st.divider()

st.markdown(
    "<p class='section-label'>05 / SECURITY EVENT LOG</p>",
    unsafe_allow_html=True
)

st.subheader("Recent Security Events")

if api_connected:

    if events:

        df = pd.DataFrame(events)

        # Format detection reasons
        if "detection_reasons" in df.columns:

            def format_reasons(value):
                try:
                    parsed = json.loads(value) if isinstance(value, str) else value
                    if isinstance(parsed, list):
                        return ", ".join(str(item) for item in parsed)
                    return str(parsed)
                except (ValueError, TypeError):
                    return str(value)

            df["detection_reasons"] = (
                df["detection_reasons"].apply(format_reasons)
            )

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

        display_columns = [
            "Timestamp",
            "Event Type",
            "Verdict",
            "Risk Score",
            "ML Prediction",
            "ML Confidence",
            "Detection Reasons",
            "Request ID"
        ]

        df = df[
            [column for column in display_columns if column in df.columns]
        ]

        st.dataframe(
            df,
            width="stretch",
            hide_index=True
        )

    else:

        st.info("No security events recorded yet.")


# --------------------------------------------------
# REFRESH DASHBOARD
# --------------------------------------------------

st.divider()

if st.button("↻  Refresh Security Data"):
    st.rerun()

st.caption(
    "PromptInjectGuard | Local AI Security Monitoring System"
)
