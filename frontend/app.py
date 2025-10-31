import streamlit as st
import requests

# Set page layout
st.set_page_config(page_title="Ollama AI Buddy", layout="wide")

# Fixed header
st.markdown("<br>", unsafe_allow_html=True)
st.markdown("""
    <div style="
        position: fixed;
        top: 0;
        left: 0;
        right: 0;
        background-color: #0e1117;
        padding: 2rem 1rem 1rem 1rem;
        z-index: 1000;
        border-bottom: 1px solid #444;
    ">
        <h1 style="margin: 0; color: white;">🤖💬 Ollama AI Buddy</h1>
    </div>
    <div style="height: 100px;"></div> <!-- Spacer below fixed header -->
""", unsafe_allow_html=True)

# Initialize chat history
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# Track whether we're waiting for a response and any queued input
if "is_waiting" not in st.session_state:
    st.session_state.is_waiting = False
if "pending_user_input" not in st.session_state:
    st.session_state.pending_user_input = None

# Display all previous messages
for sender, msg in st.session_state.chat_history:
    with st.chat_message(sender, avatar="🤖" if sender == "AI" else "🧍"):
        st.markdown(msg)

# If there is a queued message to process, render placeholder and process it
if st.session_state.is_waiting and st.session_state.pending_user_input:
    # Render the queued user message
    with st.chat_message("You", avatar="🧍"):
        st.markdown(st.session_state.pending_user_input)

    # Render the AI placeholder
    with st.chat_message("AI", avatar="🤖"):
        message_placeholder = st.empty()
        message_placeholder.markdown("⏳ Thinking...")

        try:
            res = requests.post(
                "http://localhost:8000/chat",
                json={"message": st.session_state.pending_user_input},
            )
            reply = res.json().get("response", "No response.")
        except Exception as e:
            reply = f"⚠️ Error: {e}"

        message_placeholder.markdown(
            f"<div style='border:1px solid #ccc; padding:1rem; border-radius:10px; background-color:#1e1e1e; color:white;'>{reply}</div>",
            unsafe_allow_html=True,
        )

    # Update chat history
    st.session_state.chat_history.append(("You", st.session_state.pending_user_input))
    st.session_state.chat_history.append(("AI", reply))

    # Clear waiting state and queued input, then rerun to re-enable input
    st.session_state.pending_user_input = None
    st.session_state.is_waiting = False
    st.rerun()

# Chat input (disabled while waiting)
user_input = st.chat_input("Type your message...", disabled=st.session_state.is_waiting)

# On submit, queue the message and set waiting, then rerun
if user_input and not st.session_state.is_waiting:
    st.session_state.pending_user_input = user_input
    st.session_state.is_waiting = True
    st.rerun()
