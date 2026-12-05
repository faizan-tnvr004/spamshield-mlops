"""Interactive SMS checker."""
import os

import requests
import streamlit as st

st.set_page_config(page_title="SpamShield · SMS checker", page_icon="✉")
st.html("""
<style>
.stApp {background:#f6f4eb;color:#182e2b}
header[data-testid="stHeader"] {background:transparent}
.stMainBlockContainer {max-width:47rem;padding-top:clamp(4rem,8vh,7rem)}
.mast {display:flex;align-items:center;gap:.7rem;border-bottom:2px solid #203e38;
 padding-bottom:1rem;font:700 1rem system-ui;color:#204d42}
.mast span {font-size:1.4rem}
.hero {font:normal clamp(2.8rem,8vw,4.8rem)/1.04 Georgia,serif!important;color:#182e2b;
 letter-spacing:-.035em;margin:1.4rem 0 .55rem}
.intro {font:1.05rem/1.6 system-ui;color:#394d47;margin-bottom:1.2rem}
[data-testid="stForm"] {background:white;border:1px solid #a6b3aa;padding:1.3rem}
[data-testid="stFormSubmitButton"] button {background:#184f43;color:white;border:0;
 min-height:2.8rem;padding-inline:1.4rem;font-weight:650}
[data-testid="stFormSubmitButton"] button:hover {background:#286450;color:white}
</style>
<div class="mast"><span aria-hidden="true">✉</span> SpamShield</div>
<h1 class="hero">Check an SMS</h1>
<p class="intro">Paste a text message to see how the spam classifier reads it.</p>
""")
with st.form("prediction"):
    message = st.text_area("Message text", height=145, max_chars=5000,
                           placeholder="Type or paste the message here…")
    submitted = st.form_submit_button("Check message")
if submitted:
    if not message.strip():
        st.warning("Enter a message before checking.")
    else:
        try:
            api = os.getenv("SPAMSHIELD_API_URL", "http://127.0.0.1:8000").rstrip("/")
            with st.spinner("Checking the message…"):
                response = requests.post(f"{api}/predict", json={"text": message}, timeout=10)
            if response.status_code == 422:
                st.warning("Include a word or number for the model to classify.")
            else:
                response.raise_for_status()
                result = response.json()
                confidence = float(result["confidence"])
                st.subheader("Likely spam" if result["label"] == "spam" else "Likely not spam")
                st.progress(confidence, text=f"Model confidence · {confidence:.1%}")
        except (requests.RequestException, KeyError, ValueError):
            st.error("The classifier is unavailable. Please try again shortly.")
