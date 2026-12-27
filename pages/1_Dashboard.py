
import streamlit as st
import requests
import pandas as pd
import streamlit.components.v1 as components

API_URL = "http://127.0.0.1:8000"

# --------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------

st.set_page_config(
    page_title="PromptInjectGuard",
    page_icon="🕳️",
    layout="wide"
)

# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown("""

<style>

/* ===== MAIN BACKGROUND ===== */

.stApp {
    background:
        radial-gradient(ellipse at 15% 0%, rgba(105, 65, 180, 0.13), transparent 40%),
        radial-gradient(ellipse at 85% 10%, rgba(50, 80, 150, 0.10), transparent 35%),
        linear-gradient(180deg, #0b0d17 0%, #080a10 100%);
    color: #e6e8f0;
}

/* ===== CONTENT WIDTH & SPACING ===== */

.block-container {
    padding-top: 2rem;
    padding-bottom: 2.5rem;
}

/* ===== HEADINGS ===== */

h1 {
    color: #f4f1ff !important;
    font-weight: 750 !important;
    letter-spacing: -1px;
}

h2, h3 {
    color: #e5ddff !important;
    font-weight: 650 !important;
}

p, label, .stMarkdown {
    color: #c6c9d6;
}

/* ===== DIVIDERS ===== */

hr {
    border-color: rgba(151, 125, 210, 0.18) !important;
}

/* ===== METRIC CARDS ===== */

div[data-testid="stMetric"] {
    background: linear-gradient(
        145deg,
        rgba(26, 27, 45, 0.95),
        rgba(15, 17, 28, 0.98)
    );
    border: 1px solid rgba(139, 113, 190, 0.24);
    padding: 20px 22px;
    border-radius: 16px;
    box-shadow: 0 8px 25px rgba(0, 0, 0, 0.20);
    transition: all 0.25s ease;
}

div[data-testid="stMetric"]:hover {
    border-color: rgba(167, 139, 250, 0.55);
    transform: translateY(-3px);
    box-shadow: 0 10px 30px rgba(115, 75, 190, 0.12);
}

div[data-testid="stMetricLabel"] {
    color: #a9abc0 !important;
    font-size: 0.9rem !important;
}

div[data-testid="stMetricValue"] {
    color: #d2bcff !important;
    font-size: 1.8rem !important;
    font-weight: 700 !important;
}

/* ===== BUTTONS ===== */

.stButton > button,
.stFormSubmitButton > button {
    border: 1px solid rgba(167, 139, 250, 0.4);
    border-radius: 11px;
    background: linear-gradient(135deg, #7652bd, #493274);
    color: #ffffff !important;
    font-weight: 600;
    padding: 0.55rem 1.2rem;
    transition: all 0.2s ease;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    border-color: #c4a5ff;
    background: linear-gradient(135deg, #8965d0, #5b3d92);
    box-shadow: 0 0 18px rgba(142, 103, 230, 0.22);
    transform: translateY(-1px);
}

/* ===== PROMPT INPUT ===== */

div[data-testid="stTextArea"] textarea {
    background: #10131e !important;
    color: #e8e9f2 !important;
    border: 1px solid #34334c !important;
    border-radius: 12px !important;
}

div[data-testid="stTextArea"] textarea:focus {
    border-color: #9474db !important;
    box-shadow: 0 0 0 1px rgba(148, 116, 219, 0.25) !important;
}

/* ===== SCANNER FORM ===== */

div[data-testid="stForm"] {
    background: rgba(17, 19, 31, 0.65);
    border: 1px solid rgba(126, 105, 174, 0.20);
    border-radius: 16px;
    padding: 20px;
}

/* ===== DATA TABLE ===== */

div[data-testid="stDataFrame"] {
    border: 1px solid rgba(126, 105, 174, 0.20);
    border-radius: 12px;
    overflow: hidden;
}

/* ===== SIDEBAR ===== */

section[data-testid="stSidebar"] {
    background: #0c101a;
    border-right: 1px solid rgba(126, 105, 174, 0.15);
}

/* ===== CAPTIONS ===== */

div[data-testid="stCaptionContainer"] p {
    color: #8f93a8 !important;
}

/* ===== ALERT BOXES ===== */

div[data-testid="stAlert"] {
    border-radius: 12px;
}

/* ===== SMOOTH UI ===== */

* {
    transition-duration: 0.18s;
}

</style>

""", unsafe_allow_html=True)


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.title("🕳️ PromptInjectGuard")

st.caption(
    "HYBRID PROMPT INJECTION DETECTION & PREVENTION SYSTEM"
)

st.divider()


# --------------------------------------------------
# BLACK HOLE ANIMATION
# --------------------------------------------------

components.html("""
<div style="
    height:230px;
    display:flex;
    justify-content:center;
    align-items:center;
    background:#080b12;
    overflow:hidden;
">

<style>

.blackhole {
    width:115px;
    height:115px;
    border-radius:50%;
    background:radial-gradient(
        circle,
        #000 43%,
        #111 55%,
        #000 68%
    );
    box-shadow:
        0 0 25px #ff7a18,
        0 0 55px #ff5e00,
        0 0 90px rgba(255,100,0,.35);
    position:relative;
    z-index:2;
}

.disk {
    position:absolute;
    width:230px;
    height:75px;
    border-radius:50%;
    border:7px solid #ff8c32;
    transform:rotate(-15deg);
    box-shadow:
        0 0 20px #ff5e00,
        inset 0 0 15px #ff9a3c;
    animation:spin 5s linear infinite;
}

@keyframes spin {
    from {
        transform:rotate(0deg);
    }
    to {
        transform:rotate(360deg);
    }
}

</style>

<div style="
    position:relative;
    width:250px;
    height:170px;
    display:flex;
    justify-content:center;
    align-items:center;
">
    <div class="disk"></div>
    <div class="blackhole"></div>
</div>

</div>
""", height=240)

st.markdown(
    "<p style='text-align:center;color:#f59e0b;"
    "letter-spacing:3px;'>SECURITY EVENT HORIZON</p>",
    unsafe_allow_html=True
)


# --------------------------------------------------
# DASHBOARD STATISTICS
# --------------------------------------------------

st.subheader("Security Overview")

if st.button("🔄 Refresh Dashboard"):
    st.rerun()

try:

    stats_response = requests.get(
        f"{API_URL}/v1/dashboard/stats",
        timeout=5
    )

    stats_response.raise_for_status()

    stats = stats_response.json()

    events_response = requests.get(
        f"{API_URL}/v1/dashboard/events",
        timeout=5
    )

    events_response.raise_for_status()

    events = events_response.json()["events"]

    # METRIC CARDS

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Requests",
        stats["total_requests"]
    )

    col2.metric(
        "Safe Requests",
        stats["safe_requests"]
    )

    col3.metric(
        "Blocked Attacks",
        stats["blocked_requests"]
    )

    col4.metric(
        "Attack Rate",
        f'{stats["attack_rate"]}%'
    )

except requests.exceptions.RequestException as error:

    st.error(
        "Cannot connect to PromptInjectGuard API. "
        "Make sure FastAPI is running on port 8000."
    )

    st.caption(str(error))

    stats = None
    events = []


# --------------------------------------------------
# LIVE PROMPT SECURITY SCANNER
# --------------------------------------------------

st.divider()

st.subheader("🛡️ Live Prompt Security Scanner")

st.caption(
    "Analyze and execute prompts through the protected local LLM pipeline."
)

with st.form("prompt_scanner_form"):

    user_prompt = st.text_area(
        "Enter your prompt",
        placeholder="Type a prompt to test PromptInjectGuard...",
        height=150
    )

    scan_button = st.form_submit_button(
        "🔍 Scan & Execute"
    )


if scan_button:

    if not user_prompt.strip():

        st.warning("Please enter a prompt first.")

    else:

        with st.spinner("Analyzing prompt security..."):

            try:

                scan_response = requests.post(
                    f"{API_URL}/v1/chat",
                    json={"prompt": user_prompt},
                    timeout=130
                )

                scan_response.raise_for_status()

                scan_result = scan_response.json()

                verdict = scan_result.get(
                    "verdict",
                    "UNKNOWN"
                )

                # SAFE RESULT

                if verdict == "SAFE":

                    st.success(
                        "🟢 SAFE — Prompt passed security checks"
                    )

                    st.markdown("### LLM Response")

                    st.write(
                        scan_result.get(
                            "response",
                            "No response received."
                        )
                    )

                # BLOCK RESULT

                elif verdict == "BLOCK":

                    st.error(
                        "🔴 BLOCKED — Suspicious prompt detected"
                    )

                    st.warning(
                        "PromptInjectGuard stopped this request. "
                        "The prompt was not forwarded to the LLM."
                    )

                # OTHER RESULT

                else:

                    st.warning(
                        f"Unexpected verdict: {verdict}"
                    )

                    st.json(scan_result)

            except requests.exceptions.RequestException as error:

                st.error(
                    "Could not communicate with the PromptInjectGuard API."
                )

                st.caption(str(error))


# --------------------------------------------------
# RECENT SECURITY EVENTS
# --------------------------------------------------

st.divider()

st.subheader("📋 Recent Security Events")

if events:

    df = pd.DataFrame(events)

    st.dataframe(
        df,
        width="stretch",
        hide_index=True
    )

else:

    st.info("No security events recorded yet.")
