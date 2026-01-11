# chat_ui.py
import streamlit as st
import requests
import uuid

API_URL = "http://127.0.0.1:8000/chat"


st.set_page_config(page_title="Multilingual Chatbot", layout="wide")
st.title("🌍 Multilingual Chatbot (LLM + Translation)")

# generate or persist a session id per browser session
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

with st.form("chat_form", clear_on_submit=True):
    user_input = st.text_input("You:", "")
    submit = st.form_submit_button("Send")

if submit and user_input.strip():
    payload = {"message": user_input.strip(), "session_id": st.session_state.session_id}
    try:
        r = requests.post(API_URL, json=payload, timeout=30)
        if r.status_code == 200:
            data = r.json()
            st.markdown(f"**Bot ({data.get('detected_language','en')}):** {data.get('reply')}")
            # optional show English reply
            with st.expander("English reply (debug)"):
                st.write(data.get("reply_en"))
        else:
            st.error(f"Server returned status {r.status_code}: {r.text}")
    except Exception as e:
        st.error(f"Error contacting server: {e}")
