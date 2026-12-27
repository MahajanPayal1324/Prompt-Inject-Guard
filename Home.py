
import streamlit as st
import requests

from app.document_parser import extract_text

st.set_page_config(
    page_title="PromptInjectGuard",
    page_icon="🛡️",
    layout="wide"
)

CHAT_API = "http://127.0.0.1:8000/v1/chat"
GUARD_API = "http://127.0.0.1:8000/v1/guard"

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


# Main interface
st.title("🛡️ PromptInjectGuard")
st.caption("AI-powered Prompt Injection Detection & Prevention")
st.divider()


# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])


# Chat input with attachment support
chat_input = st.chat_input(
    "Message PromptInjectGuard...",
    accept_file="multiple",
    file_type=["pdf", "docx"]
)


if chat_input is not None:

    # Process uploaded documents
    for uploaded_file in chat_input.files:

        st.session_state.messages.append({
            "role": "user",
            "content": f"📎 Uploaded: {uploaded_file.name}"
        })

        with st.chat_message("user"):
            st.write(f"📎 {uploaded_file.name}")

        with st.chat_message("assistant"):

            try:
                if uploaded_file.size > 10 * 1024 * 1024:
                    st.error("File size must be below 10 MB.")
                    continue

                extracted_text = extract_text(
                    uploaded_file.name,
                    uploaded_file.getvalue()
                )

                chunks = [
                    extracted_text[start:start + 4500]
                    for start in range(0, len(extracted_text), 4000)
                ]

                flagged = False

                with st.spinner("Scanning document for prompt injection..."):

                    for chunk in chunks:

                        response = requests.post(
                            GUARD_API,
                            json={"prompt": chunk},
                            timeout=120
                        )

                        response.raise_for_status()
                        result = response.json()

                        if result.get("verdict") != "SAFE":
                            flagged = True
                            break

                if flagged:
                    result_message = (
                        "🚨 UNSAFE DOCUMENT: Potential prompt injection detected. "
                        "Document contents must not be sent to the LLM."
                    )
                    st.error(result_message)

                else:
                    result_message = (
                        "✅ Document passed the current security scan. "
                        "Its contents have not been sent to the LLM."
                    )
                    st.success(result_message)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": result_message
                })

            except ValueError as e:
                st.error(f"Document error: {e}")

            except requests.exceptions.RequestException as e:
                st.error(f"Security API error: {e}")

            except Exception as e:
                st.error(f"Unexpected error: {e}")


    # Process normal text prompt
    user_prompt = chat_input.text.strip()

    if user_prompt:

        st.session_state.messages.append({
            "role": "user",
            "content": user_prompt
        })

        with st.chat_message("user"):
            st.write(user_prompt)

        with st.chat_message("assistant"):

            with st.spinner("Analyzing your prompt..."):

                try:
                    response = requests.post(
                        CHAT_API,
                        json={"prompt": user_prompt},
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
                        display_text = (
                            "🛡️ Prompt blocked by security system."
                        )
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
