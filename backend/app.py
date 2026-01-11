import os
import openai
from dotenv import load_dotenv
from fastapi import FastAPI
from pydantic import BaseModel
from typing import Optional, Dict, List
from utils import detect_language
from translator import translate_to_en, translate_from_en

# Load environment variables
load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")  # fallback model
HOST = os.getenv("HOST", "127.0.0.1")
PORT = int(os.getenv("PORT", 8000))

openai.api_key = OPENAI_API_KEY

app = FastAPI(title="Multilingual Chatbot API")

# Simple in-memory session store
SESSIONS: Dict[str, List[Dict]] = {}

class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None
    max_tokens: Optional[int] = 500

@app.post("/chat")
async def chat_endpoint(chat_req: ChatRequest):
    user_text = chat_req.message
    session_id = chat_req.session_id or "default"

    # 1) Detect language
    detected_lang = detect_language(user_text)

    # 2) Translate to English
    english_input = translate_to_en(user_text)
    src_lang = detected_lang

    # 3) Prepare message history
    if session_id not in SESSIONS:
        SESSIONS[session_id] = [
            {"role": "system", "content": "You are a helpful multilingual assistant. Answer clearly and politely."}
        ]
    SESSIONS[session_id].append({"role": "user", "content": english_input})

    # 4) Call OpenAI API
    try:
        resp = openai.ChatCompletion.create(
            model=OPENAI_MODEL,
            messages=SESSIONS[session_id],
            max_tokens=chat_req.max_tokens,
            temperature=0.7,
        )
        english_reply = resp["choices"][0]["message"]["content"].strip()
    except Exception as e:
        import traceback
        print("🔥 OpenAI API Error:")
        traceback.print_exc()
        english_reply = "Sorry, I could not generate a response at the moment."

    # 5) Append assistant reply
    SESSIONS[session_id].append({"role": "assistant", "content": english_reply})

    # 6) Translate reply back
    final_reply = translate_from_en(english_reply, src_lang if src_lang else detected_lang)

    return {
        "reply": final_reply,
        "reply_en": english_reply,
        "detected_language": src_lang or detected_lang,
        "session_id": session_id
    }

@app.get("/health")
async def health():
    return {"status": "ok"}