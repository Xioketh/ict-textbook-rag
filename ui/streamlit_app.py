import logging
import os
import re

import requests
import streamlit as st
from google.auth.exceptions import GoogleAuthError
from google.auth.transport.requests import Request
from google.oauth2 import id_token

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000").rstrip("/")
LINKEDIN_URL = "https://www.linkedin.com/in/kethaka-janadithya-ranasinghe-a73ab7242/"  
log = logging.getLogger(__name__)

STARTERS = [
    "📊 What is an electronic spreadsheet?",
    "🖱️ What are the three types of peripheral devices?",
    "🔁 What is an array?",
    "📡 What is a sensor?",
    "🔢 Which function finds the highest value in a spreadsheet?",
    "🤖 Name three devices that use microcontrollers.",
]
NOT_IN_BOOK = ("🤔 Hmm, I couldn't find that in your Grade 9 ICT textbook. "
               "Try asking about something from your lessons, like spreadsheets, Scratch or micro:bit!")
BUSY = "😅 Lots of students are asking questions right now! Please wait a minute and try again."
OFFLINE = "🔌 Oops, I couldn't get an answer just now. Please try again in a moment."
# The API appends "(Lesson L, page P)" to the answer; we show those as tags instead.
TRAILING_CITES = re.compile(r"(\s*\(Lesson \d+, page \d+\))+\s*$")


def auth_headers() -> dict:
    """Identity token for a private Cloud Run API. Local http:// URLs need none."""
    if not API_URL.startswith("https://"):
        return {}
    token = id_token.fetch_id_token(Request(), API_URL)
    return {"Authorization": f"Bearer {token}"}


def ask_api(question: str) -> dict:
    """Return an assistant message: {kind, text, coverage, citations}."""
    try:
        r = requests.post(f"{API_URL}/ask", json={"question": question},
                          headers=auth_headers(), timeout=60)
        if r.status_code == 429:
            return {"kind": "error", "text": BUSY}
        r.raise_for_status()
        data = r.json()
    except (requests.RequestException, GoogleAuthError, ValueError):
        log.exception("ask failed")
        return {"kind": "error", "text": OFFLINE}

    if data["coverage"] == "none":
        return {"kind": "not_in_book", "text": NOT_IN_BOOK}
    return {"kind": "answer", "coverage": data["coverage"],
            "text": TRAILING_CITES.sub("", data["answer"]),
            "citations": data["citations"]}


def render_assistant(msg: dict):
    if msg["kind"] != "answer":
        st.markdown(msg["text"])
        return
    if msg["coverage"] == "partial":
        st.markdown(":yellow-badge[💡 Your textbook only covers part of this]")
    st.markdown(msg["text"])
    if cites := msg["citations"]:
        st.markdown(" ".join(f":blue-badge[📖 Lesson {c['lesson']} · page {c['page']}]" for c in cites))
        pages = [str(p) for p in sorted({c["page"] for c in cites})]
        where = f"page {pages[0]}" if len(pages) == 1 else f"pages {', '.join(pages[:-1])} and {pages[-1]}"
        st.caption(f"Open your textbook to {where} to read more.")


st.set_page_config(page_title="ICT Study Buddy", page_icon="💻")
st.title("💻 Grade 9 ICT Study Buddy")
st.caption("Ask me anything from your Grade 9 ICT textbook. "
           "I'll answer from the book and tell you which page to read! 📚")

if "messages" not in st.session_state:
    st.session_state.messages = []
messages = st.session_state.messages

starters = st.empty()
picked = None
if not messages:
    with starters.container():
        st.markdown("**Not sure what to ask? Try one of these:**")
        cols = st.columns(2)
        for i, q in enumerate(STARTERS):
            if cols[i % 2].button(q, key=f"starter{i}", width="stretch"):
                picked = q.split(" ", 1)[1]  # drop the emoji

for m in messages:
    with st.chat_message(m["role"], avatar="🧑‍🎓" if m["role"] == "user" else "🎓"):
        if m["role"] == "user":
            st.markdown(m["text"])
        else:
            render_assistant(m)

typed = st.chat_input("Ask a question about your ICT textbook…", max_chars=300)
question = (picked or typed or "").strip()

if (picked or typed) and len(question) < 2:
    st.toast("Please type a full question so I can help! 🙂")
elif question:
    starters.empty()
    messages.append({"role": "user", "text": question})
    with st.chat_message("user", avatar="🧑‍🎓"):
        st.markdown(question)
    with st.chat_message("assistant", avatar="🎓"):
        with st.spinner("Looking through your textbook… 📖"):
            reply = ask_api(question)
        render_assistant(reply)
    messages.append({"role": "assistant", **reply})

if messages and st.button("🧹 Start a new chat"):
    messages.clear()
    st.rerun()

# st.bottom is the pinned area that holds the chat input; anything added after
# st.chat_input shows below it.
st.bottom.caption(f"Developed by [Kethaka Ranasinghe]({LINKEDIN_URL})")
