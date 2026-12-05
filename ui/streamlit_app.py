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

# lesson_number -> (emoji, short_title, full_title, page_range)
LESSONS: dict[int, tuple[str, str, str, str]] = {
    1: ("🖥️", "Computer Specs", "Preparation of Computer Specifications", "pages 1–21"),
    2: ("📊", "Spreadsheets", "Electronic Spreadsheets", "pages 22–28"),
    3: ("🔁", "Programming", "Programming", "pages 29–46"),
    4: ("🤖", "Microcontrollers", "Use of Microcontrollers", "pages 47–65"),
    5: ("🌐", "Networks", "Computer Networks", "pages 66–74"),
    6: ("🌍", "ICT & Society", "ICT and Society", "pages 75–82"),
}

TOPIC_STARTERS: dict[str, list[str]] = {
    "✨ Popular": [
        "📊 What is an electronic spreadsheet?",
        "🖱️ What are the three types of peripheral devices?",
        "🔁 What is an array?",
        "🤖 Name three devices that use microcontrollers.",
    ],
    "🖥️ Specs": [
        "🖱️ What are the three types of peripheral devices?",
        "⚡ What units are used to measure processor speed?",
        "🔌 What connector hooks up a computer to a wired network?",
    ],
    "📊 Sheets": [
        "📊 What is an electronic spreadsheet?",
        "🔢 Which function finds the highest value in a spreadsheet?",
        "📝 What part of the spreadsheet shows what you type into a cell?",
    ],
    "🔁 Code": [
        "🔁 What is an array?",
        "🐱 What are the three repetition control structures in Scratch?",
        "🔄 What term is used for putting one loop inside another?",
    ],
    "🤖 micro:bit": [
        "📡 What is a sensor?",
        "🤖 Name three devices that use microcontrollers.",
        "💡 How many LEDs does a micro:bit use to create patterns?",
    ],
    "🌐 Networks": [
        "🌐 What are the two main purposes of a computer network?",
        "🔀 How does a switch direct data between computers on a network?",
        "📡 What wireless media connect devices without cables?",
    ],
    "🌍 Society": [
        "🌍 What is the digital divide?",
        "♻️ What is the 3R concept for managing electronic waste?",
        "💼 What are the job duties of a Database Administrator?",
    ],
}

NOT_IN_BOOK = (
    "Hmm, I couldn't find that in your Grade 9 ICT textbook. "
    "Try asking about one of your 6 lessons — like spreadsheets, Scratch, micro:bit, or networks!"
)
BUSY = "Lots of students are asking questions right now! Please wait a moment and tap Try again."
OFFLINE = "Oops, I couldn't get an answer just now. Please try again in a moment."
# The API appends "(Lesson L, page P)" to the answer; we show those as tags instead.
TRAILING_CITES = re.compile(r"(\s*\(Lesson \d+, page \d+\))+\s*$")

MOBILE_CSS = """
<style>
.stMainBlockContainer {
    max-width: 46rem;
    padding-top: 2.25rem;
    padding-bottom: 5.5rem;
}
.hero-title {
    font-family: 'Fredoka', sans-serif;
    font-size: clamp(1.5rem, 5.5vw, 2.2rem);
    font-weight: 600;
    line-height: 1.2;
    margin: 0.25rem 0 0.4rem 0;
}
.hero-subtitle {
    font-size: clamp(0.92rem, 3.2vw, 1rem);
    opacity: 0.85;
    line-height: 1.45;
    margin: 0 0 1.1rem 0;
}
.compact-title {
    font-family: 'Fredoka', sans-serif;
    font-size: clamp(1.05rem, 4.2vw, 1.3rem);
    font-weight: 600;
    line-height: 1.2;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}
.st-key-starter_grid button {
    justify-content: flex-start;
    text-align: left;
    padding: 0.65rem 0.9rem;
    min-height: 46px;
    line-height: 1.35;
}
.st-key-starter_grid button:hover {
    border-color: #6A55F5;
}
[data-testid="stChatInputTextArea"] {
    font-size: 16px !important;
}
@media (max-width: 640px) {
    .stMainBlockContainer {
        padding-top: 1.5rem;
        padding-left: 0.85rem;
        padding-right: 0.85rem;
    }
    [data-testid="stChatMessage"] {
        padding: 0.65rem 0.7rem;
        gap: 0.55rem;
    }
    .st-key-starter_grid button {
        min-height: 48px;
    }
}
</style>
"""


def auth_headers() -> dict:
    """Identity token for a private Cloud Run API. Local http:// URLs need none."""
    if not API_URL.startswith("https://"):
        return {}
    token = id_token.fetch_id_token(Request(), API_URL)
    return {"Authorization": f"Bearer {token}"}


def ask_api(question: str) -> dict:
    """Return an assistant message: {kind, text, coverage?, citations?, icon?, retry_question?}."""
    try:
        r = requests.post(
            f"{API_URL}/ask",
            json={"question": question},
            headers=auth_headers(),
            timeout=60,
        )
        if r.status_code == 429:
            return {"kind": "error", "icon": "😅", "text": BUSY, "retry_question": question}
        r.raise_for_status()
        data = r.json()
    except (requests.RequestException, GoogleAuthError, ValueError):
        log.exception("ask failed")
        return {"kind": "error", "icon": "🔌", "text": OFFLINE, "retry_question": question}

    if data["coverage"] == "none":
        return {"kind": "not_in_book", "text": NOT_IN_BOOK}
    return {
        "kind": "answer",
        "coverage": data["coverage"],
        "text": TRAILING_CITES.sub("", data["answer"]),
        "citations": data["citations"],
    }


def format_citations(cites: list[dict]) -> tuple[str, str]:
    """Deduplicate citations and build badge markdown + page guidance caption."""
    unique = sorted({(c["lesson"], c["page"]) for c in cites})
    badges = []
    for lesson, page in unique:
        info = LESSONS.get(lesson)
        label = f"Lesson {lesson} · {info[1]} · page {page}" if info else f"Lesson {lesson} · page {page}"
        badges.append(f":blue-badge[📖 {label}]")

    pages = [str(p) for p in sorted({page for _, page in unique})]
    where = f"page {pages[0]}" if len(pages) == 1 else f"pages {', '.join(pages[:-1])} and {pages[-1]}"
    return " ".join(badges), f"Open your textbook to {where} to read more."


def render_book_popover(label: str):
    """Compact popover showing the 6 Grade 9 ICT lessons and usage tip."""
    with st.popover(label, help="Textbook lessons & info"):
        st.markdown("**📚 Grade 9 ICT Textbook**")
        st.markdown(
            "\n".join(
                f"- {emoji} **Lesson {num}:** {full} *({pages})*"
                for num, (emoji, _, full, pages) in LESSONS.items()
            )
        )
        st.divider()
        st.caption(
            "💡 Each question is answered on its own — include the topic in every message "
            "(for example, *\"Give an example of a sensor\"*)."
        )


def render_assistant(msg: dict, idx: int, is_last: bool) -> str | None:
    """Render an assistant message; returns a question to retry if the user taps Try again."""
    if msg["kind"] == "not_in_book":
        st.info(msg["text"], icon="🤔")
        if is_last:
            st.caption("Tap **📚** at the top to see all 6 lessons in your textbook.")
        return None

    if msg["kind"] == "error":
        st.warning(msg["text"], icon=msg.get("icon", "⚠️"))
        if is_last and (retry_q := msg.get("retry_question")):
            if st.button("🔁 Try again", key=f"retry_{idx}"):
                return retry_q
        return None

    if msg["coverage"] == "partial":
        st.markdown(":yellow-badge[💡 Partially covered in your textbook]")
    st.markdown(msg["text"])
    if cites := msg.get("citations"):
        badges_md, page_hint = format_citations(cites)
        st.markdown(badges_md)
        st.caption(page_hint)
    return None


st.set_page_config(page_title="ICT Study Buddy", page_icon="💻")
st.html(MOBILE_CSS)

if "messages" not in st.session_state:
    st.session_state.messages = []
messages: list[dict] = st.session_state.messages

picked: str | None = None

if not messages:
    with st.container(horizontal=True, horizontal_alignment="right", vertical_alignment="center"):
        render_book_popover("📚 Textbook")

    st.html(
        '<h1 class="hero-title">💻 Grade 9 ICT Study Buddy</h1>'
        '<p class="hero-subtitle">Ask anything from your Grade 9 ICT textbook — '
        "I'll answer from the book and show you which pages to read! 📚</p>"
    )

    st.markdown("**Not sure what to ask? Pick a topic:**")
    topic = st.pills(
        "Topic",
        list(TOPIC_STARTERS.keys()),
        default="✨ Popular",
        selection_mode="single",
        label_visibility="collapsed",
    )
    active_topic = topic or "✨ Popular"
    starters = TOPIC_STARTERS[active_topic]
    with st.container(key="starter_grid"):
        cols = st.columns(2)
        for i, q in enumerate(starters):
            if cols[i % 2].button(q, key=f"starter_{active_topic}_{i}", width="stretch"):
                picked = q.split(" ", 1)[1]  # drop the leading emoji
else:
    with st.container(
        horizontal=True,
        wrap=False,
        horizontal_alignment="distribute",
        vertical_alignment="center",
        gap="small",
    ):
        st.html('<div class="compact-title">💻 ICT Study Buddy</div>')
        with st.container(
            horizontal=True,
            wrap=False,
            width="content",
            vertical_alignment="center",
            gap="small",
        ):
            render_book_popover("📚")
            if st.button("🔄 New", key="new_chat", help="Start a new chat"):
                messages.clear()
                st.session_state.pop("pending_question", None)
                st.rerun()

retry_question: str | None = None
for i, m in enumerate(messages):
    is_last = i == len(messages) - 1 and not st.session_state.get("pending_question")
    with st.chat_message(m["role"], avatar="🧑‍🎓" if m["role"] == "user" else "🎓"):
        if m["role"] == "user":
            st.markdown(m["text"])
        else:
            retry_question = render_assistant(m, i, is_last=is_last) or retry_question

if pending := st.session_state.pop("pending_question", None):
    with st.chat_message("assistant", avatar="🎓"):
        with st.spinner("Looking through your textbook… 📖"):
            reply = ask_api(pending)
        messages.append({"role": "assistant", **reply})
        render_assistant(reply, len(messages) - 1, is_last=True)

typed = st.chat_input(
    "Ask a complete question (e.g. What is an array?)…",
    max_chars=300,
)
# st.bottom is the pinned area that holds the chat input; anything added after
# st.chat_input shows below it.
st.bottom.caption(f"Developed by [Kethaka Ranasinghe]({LINKEDIN_URL})")

if retry_question:
    if messages and messages[-1]["role"] == "assistant":
        messages.pop()
    st.session_state.pending_question = retry_question
    st.rerun()

raw_input = picked or typed
question = (raw_input or "").strip()
if raw_input and len(question) < 2:
    st.toast("Please type a full question so I can help! 🙂")
elif question:
    messages.append({"role": "user", "text": question})
    st.session_state.pending_question = question
    st.rerun()
