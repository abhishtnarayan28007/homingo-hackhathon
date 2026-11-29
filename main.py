import os
import logging
from typing import Optional
import requests
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel
from google import genai
from google.genai import types
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[logging.FileHandler("pipeline2.log",encoding="utf-8"), logging.StreamHandler()]
)
logger = logging.getLogger("AlertPipeline")

load_dotenv()
BOT_TOKEN = os.getenv("MY_TELEGRAM_BOT")
CHAT_ID = os.getenv("chat_id")
Gemini_API_Key = os.getenv("GEMINI_API_KEY")
# Explicitly pass api_key so genai.Client() always finds it
ai_client = genai.Client(api_key=Gemini_API_Key) 
app = FastAPI(title="Deadpool Alert Engine")

class LeadPayload(BaseModel):
    lead_id: str
    name: str
    phone: str
    source: str       # e.g., "Meta Ad - Noida 3BHK", "Website Form"
    raw_message: str  # Messy customer inquiry text

    # NEW: Structured Schema that forces the AI to return predictable fields
class AIAnalysis(BaseModel):
    detected_language: str  # "en" or "hi" (English or Hinglish)
    urgency_tier: str       # "HOT", "WARM", or "LOW/SPAM"
    extracted_intent: str   # 1-line clean summary of budget, location, or need
    suggested_reply: str    # Ready-to-copy WhatsApp/call opening line for sales rep