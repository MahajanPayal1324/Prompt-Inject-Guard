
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
.stApp {
    background: radial-gradient(circle at top, #1b1930, #090b12 70%);
    color: #e8eaf2;
}

h1, h2, h3 {
    color: #f4f0ff !important;
}

div[data-testid="stMetric"] {
    background: linear-gradient(145deg, #17172a, #10121c);
    border: 1px solid #373250;
    padding: 20px;
    border-radius: 15px;
    box-shadow: 0 4px 18px rgba(0, 0, 0, 0.2);
}

div[data-testid="stMetricLabel"] {
    color: #b8b2d0 !important;
}

div[data-testid="stMetricValue"] {
    color: #c4a5ff !important;
}

section[data-testid="stSidebar"] {
    background: #0c111b;
}

.stButton > button {
    border: 1px solid #7055b5;
    border-radius: 10px;
    background: linear-gradient(90deg, #6c43a5, #493275);
    color: white;
    font-weight: 600;
    transition: 0.2s ease;
}

.stButton > button:hover {
    border-color: #c4a5ff;
    color: white;
    box-shadow: 0 0 12px rgba(167, 139, 250, 0.25);
}

textarea {
    border-radius: 12px !important;
}

hr {
    border-color: #29283d;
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
