
import streamlit as st
import requests

st.set_page_config(
    page_title="PromptInjectGuard",
    page_icon="🛡️",
    layout="wide"
)

API_URL = "http://127.0.0.1:8000/v1/chat"

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Sidebar
with st.sidebar:
    st.title("🛡️ PromptInjectGuard")

    if st.button("＋ New Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.divider()
    st.caption("Secure AI Chat")

# Main page
st.title("🛡️ PromptInjectGuard")
st.caption("AI-powered Prompt Injection Detection & Prevention")
st.divider()

# Display previous messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

# Chat input
prompt = st.chat_input("Enter your prompt here...")

if prompt:
    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("user"):
        st.write(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Analyzing your prompt..."):
            try:
                response = requests.post(
                    API_URL,
                    json={"prompt": prompt},
                    timeout=120
                )

                response.raise_for_status()
                data = response.json()

                verdict = data.get("verdict", "UNKNOWN")
                message = data.get("message", "")
                answer = data.get("response")

                st.write(f"**Security verdict: {verdict}**")

                if message:
                    st.write(message)

                if verdict == "BLOCK":
                    display_text = "🛡️ Prompt blocked by security system."
                    st.warning(display_text)

                elif answer:
                    display_text = answer
                    st.write(answer)

                else:
                    display_text = message or "No response returned."

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": display_text
                })

            except requests.exceptions.RequestException as e:
                st.error(f"Backend connection error: {e}")
