import streamlit as st
import requests

# Backend API URL
API_URL = "http://127.0.0.1:8000/chat"

st.set_page_config(
    page_title="VELLOE AI Chat",
    page_icon="🤖",
    layout="centered"
)

st.title("🤖 VELLOE AI Assistant")
st.write("Ask anything in natural English")

# -----------------------------
# SESSION MEMORY
# -----------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []

# -----------------------------
# DISPLAY CHAT HISTORY
# -----------------------------
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# -----------------------------
# USER INPUT
# -----------------------------
user_input = st.chat_input("Type your question here...")

if user_input:

    # Save + show user message
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    # -----------------------------
    # CALL BACKEND SAFELY
    # -----------------------------
    answer = ""

    try:
        response = requests.post(
            API_URL,
            json={"question": user_input},
            timeout=90
        )

        # ❗ IMPORTANT: avoid JSON crash
        if response.status_code != 200:
            answer = f"Server Error: {response.text}"
        else:
            try:
                data = response.json()
                answer = data.get("answer", "No response received")
            except Exception:
                answer = f"Invalid JSON response: {response.text}"

    except Exception as e:
        answer = f"Connection Error: {str(e)}"

    # -----------------------------
    # SHOW ASSISTANT RESPONSE
    # -----------------------------
    st.session_state.messages.append({"role": "assistant", "content": answer})
    with st.chat_message("assistant"):
        st.markdown(answer)
