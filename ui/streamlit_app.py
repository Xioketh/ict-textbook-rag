import os

import requests
import streamlit as st
from google.auth.exceptions import GoogleAuthError
from google.auth.transport.requests import Request
from google.oauth2 import id_token

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000").rstrip("/")


def auth_headers() -> dict:
    """Identity token for a private Cloud Run API. Local http:// URLs need none."""
    if not API_URL.startswith("https://"):
        return {}
    token = id_token.fetch_id_token(Request(), API_URL)
    return {"Authorization": f"Bearer {token}"}


st.title("Grade 9 ICT Textbook Assistant")

with st.form("ask"):
    question = st.text_input("Your question", max_chars=300)
    submitted = st.form_submit_button("Ask")

if submitted and len(question.strip()) >= 2:
    try:
        with st.spinner("Thinking..."):
            r = requests.post(f"{API_URL}/ask", json={"question": question.strip()},
                              headers=auth_headers(), timeout=60)
        if r.status_code == 429:
            st.warning("Too many questions right now. Please try again later.")
            st.stop()
        r.raise_for_status()
    except (requests.RequestException, GoogleAuthError) as e:
        st.error(f"Could not get an answer: {e}")
    else:
        data = r.json()
        if data["coverage"] == "partial":
            st.warning("Partly covered by the textbook")
        st.write(data["answer"])