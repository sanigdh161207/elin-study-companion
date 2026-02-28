"""
Explain Like I'm New - Study Companion
A Streamlit chatbot that uses Groq's API to explain complex topics simply.
"""

import streamlit as st

# Page config must be the first Streamlit command — ensures something renders.
st.set_page_config(page_title="ELIN Study Companion", page_icon="🧠", layout="centered")

# Show main UI immediately so the page is never blank.
st.title("🧠 Explain Like I'm New")
st.markdown(
    "Ask about any complex topic—I'll explain it in simple terms, "
    "using analogies and clear language suited to your chosen level."
)

# =============================================================================
# CONFIGURATION — Groq API (lazy init so the app never blanks).
# =============================================================================
GROQ_API_KEY = "YOUR_GROQ_API_KEY_HERE"  # Paste your key from https://console.groq.com
GROQ_MODEL = "llama-3.3-70b-versatile"

def get_groq_client():
    """Lazy-init Groq client; returns None if key missing or init fails."""
    if not GROQ_API_KEY or GROQ_API_KEY == "YOUR_GROQ_API_KEY_HERE":
        return None
    try:
        from groq import Groq
        return Groq(api_key=GROQ_API_KEY)
    except Exception:
        return None

if "groq_client" not in st.session_state:
    st.session_state.groq_client = get_groq_client()

client = st.session_state.groq_client

# =============================================================================
# SIDEBAR - Difficulty level
# =============================================================================
with st.sidebar:
    st.header("Settings")
    selected_difficulty = st.selectbox(
        "Select Difficulty Level",
        options=["5-year-old", "High Schooler", "College Freshman"],
        index=1,
        help="Choose the level at which topics will be explained.",
    )

# =============================================================================
# STATE - Chat history
# =============================================================================
if "messages" not in st.session_state:
    st.session_state.messages = []

# Render all previous messages.
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# =============================================================================
# CHAT INPUT & LOGIC
# =============================================================================
if prompt := st.chat_input(
    "E.g., Explain Ensemble Learning, Jacobians, or Pointers in C"
):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    system_instruction = (
        "You are an 'Explain Like I'm New' Study Companion. The user wants to "
        "learn about a topic. You must explain it at the level of a "
        f"{selected_difficulty}. Use highly relatable analogies, short bullet "
        "points, and avoid unexplained jargon."
    )

    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        try:
            if client is None:
                msg = (
                    "⚠️ Please set your `GROQ_API_KEY` in app.py and restart, "
                    "or check that the key is valid and `groq` is installed."
                )
                message_placeholder.markdown(msg)
                st.session_state.messages.append({"role": "assistant", "content": msg})
            else:
                chat_completion = client.chat.completions.create(
                    messages=[
                        {"role": "system", "content": system_instruction},
                        {"role": "user", "content": prompt},
                    ],
                    model=GROQ_MODEL,
                )
                text = chat_completion.choices[0].message.content
                message_placeholder.markdown(text)
                st.session_state.messages.append({"role": "assistant", "content": text})
        except Exception as e:
            st.error(f"Something went wrong: {e}")
            err_msg = f"Sorry, an error occurred: {e}"
            st.session_state.messages.append({"role": "assistant", "content": err_msg})
