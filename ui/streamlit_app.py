import os

import requests
import streamlit as st

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")

st.title("Grade 9 ICT Textbook Assistant")

with st.form("ask"):
    question = st.text_input("Your question", max_chars=300)
    submitted = st.form_submit_button("Ask")

if submitted and len(question.strip()) >= 2:
    try:
        with st.spinner("Thinking..."):
            r = requests.post(f"{API_URL}/ask", json={"question": question.strip()}, timeout=60)
            r.raise_for_status()
    except requests.RequestException as e:
        st.error(f"Could not get an answer: {e}")
    else:
        data = r.json()
        if data["coverage"] == "partial":
            st.warning("Partly covered by the textbook")
        st.write(data["answer"])
