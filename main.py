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

# NEW: The AI Brain Function
def analyze_lead_with_ai(lead: LeadPayload) -> Optional[AIAnalysis]:
    """Sends messy lead text to the LLM and forces a strict Pydantic response."""
    system_prompt = (
        "You are a sharp Indian B2B sales assistant. Analyze incoming customer inquiries "
        "(which may be in English or Hinglish). Classify urgency as HOT (clear budget/timeline/ready to buy), "
        "WARM (general inquiry), or LOW/SPAM (gibberish/job seeker). "
        "Keep extracted_intent under 15 words and suggested_reply natural for WhatsApp. "
        "Detect the exact language/script of the customer's raw_message: "
        " 'English', 'Hindi' (Devanagari script), or 'Hinglish' (Hindi written in Roman/English script). "
        "- If the customer wrote in English, reply in natural professional English. "
    "- If the customer wrote in Hinglish (e.g., 'bhaiya rate kya hai'), reply in polite, natural Hinglish (Roman script, NOT Devanagari). "
    "- If the customer wrote in Hindi (Devanagari script), reply in polite Hindi (Devanagari script)."
    )
    user_prompt = (
        f"Source: {lead.source}\n"
        f"Customer Name: {lead.name}\n"
        f"Inquiry: {lead.raw_message}"
    )
    # NEW: Call Gemini with our prompt and force it to return our AIAnalysis Pydantic structure
    try:
        response = ai_client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=user_prompt,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                response_mime_type="application/json",
                response_schema=AIAnalysis,
                temperature=0.2,
            )
        )
        return response.parsed

    except Exception as ai_err:
        # If Gemini is down or rate-limited, log a warning and return None instead of crashing
        logger.warning(f"⚠️ AI analysis failed for {lead.lead_id}, using raw fallback: {ai_err}")
        return None

def send_telegram_alert(payload: LeadPayload, ai_data: Optional[AIAnalysis]) -> bool:
    """Sends a formatted Markdown message to your Telegram chat via Deadpool."""
    if ai_data:
        text = (
            f"⚔️ *DEADPOOL AI ALERT ENGINE* ⚔️\n\n"
            f"🚨 *Urgency:*  `{ai_data.urgency_tier}`\n"
            f"🧠 *AI Intent:*  {ai_data.extracted_intent}\n"
            f"💬 *Suggested Reply:*  {ai_data.suggested_reply}\n\n"
            f"🆔 *Lead ID:*  `{payload.lead_id}`\n"
            f"👤 *Name:*  `{payload.name}`\n"
            f"📞 *Phone:*  `{payload.phone}`\n"
            f"🌐 *Source:*  `{payload.source}`\n\n"
            f"📝 *Raw Message:*  {payload.raw_message}"
        )
    else:
        text = (
            f"⚠️ *DEADPOOL ALERT ENGINE (Raw Fallback)* ⚠️\n\n"
            f"🆔 *Lead ID:*  `{payload.lead_id}`\n"
            f"👤 *Name:*  `{payload.name}`\n"
            f"📞 *Phone:*  `{payload.phone}`\n"
            f"🌐 *Source:*  `{payload.source}`\n\n"
            f"📝 *Raw Message:*  {payload.raw_message}"
        )

    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    response = requests.post(
        url,
        json={"chat_id": CHAT_ID, "text": text, "parse_mode": "Markdown"},
        timeout=5
    )
    return response.ok

@app.get("/")
def home():
    return {
        "status": "online",
        "system": "Deadpool Alert Engine",
        "message": "Server is up and listening for incoming events!"
    }

@app.post("/webhook/alert")
def receive_alert(payload: LeadPayload):
    logger.info(f"📥 Received Webhook Lead ID: {payload.lead_id} from {payload.source} [{payload.name}]")
    try:
        logger.info(f"🧠 Analyzing lead {payload.lead_id} with Gemini AI...")
        ai_insights = analyze_lead_with_ai(payload)

        logger.info(f"🚀 Dispatching alert {payload.lead_id} to Deadpool Telegram channel...")
        success = send_telegram_alert(payload, ai_insights)

        if not success:
            logger.error(f"⚠️ Telegram rejected message for {payload.lead_id}")
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="Telegram API rejected the alert request."
            )

        logger.info(f"✅ Successfully dispatched lead {payload.lead_id}!")
        return {
            "status": "success",
            "lead_id": payload.lead_id,
            "ai_urgency": ai_insights.urgency_tier if ai_insights else "FALLBACK",
            "action": "dispatched_to_deadpool"
        }

    except requests.exceptions.RequestException as net_err:
        logger.error(f"📡 Telegram Network Failure for {payload.lead_id}: {net_err}")
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Failed to reach Telegram servers: {net_err}"
        )

    except HTTPException:
        raise

    except Exception as err:
        logger.error(f"❌ Failed to process lead {payload.lead_id}. Error: {err}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Pipeline processing failed: {err}"
        )