import time
import os
import logging
from typing import Optional
import requests
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, status, BackgroundTasks
from pydantic import BaseModel
from google import genai
from google.genai import types
import urllib.parse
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
OLOSTEP_API_KEY = os.getenv("OLOSTEP_API_KEY")
app = FastAPI(title="Deadpool Alert Engine")

class LeadPayload(BaseModel):
    lead_id: str
    name: str
    phone: str
    source: str       # e.g., "Meta Ad - Noida 3BHK", "Website Form"
    raw_message: str  # Messy customer inquiry text

    # NEW: Structured Schema that forces the AI to return predictable fields
class AIAnalysis(BaseModel):
    detected_language: str # "English", "Hindi" (Devanagari), or "Hinglish" (Roman script)  
    urgency_tier: str       # "HOT", "WARM", or "LOW/SPAM"
    extracted_intent: str   # 1-line clean summary of budget, location, or need
    suggested_reply: str    # Ready-to-copy WhatsApp/call opening line for sales rep
    company_summary: Optional[str] = ""  # Optional summary of the company/website if enriched via Olostep


FREE_EMAIL_DOMAINS = {"gmail.com", "yahoo.com", "hotmail.com", "outlook.com", "icloud.com", "rediffmail.com"}

def find_website_in_message(message: str) -> str:
    """Finds either a direct URL or a corporate email domain inside the lead message."""
    for raw_word in message.split():
        word = raw_word.strip(".,!?()\"'")

        # 1. Check if the word is already a website link
        if word.startswith("http://") or word.startswith("https://"):
            return word
        if word.startswith("www."):
            return "https://" + word

        # 2. Check if the word is a business email (e.g., vikram@godrejproperties.com)
        if "@" in word and "." in word.split("@")[-1]:
            domain = word.split("@")[-1].lower()
            if domain not in FREE_EMAIL_DOMAINS:
                return "https://" + domain

    return ""



def verify_lead_with_olostep(lead: LeadPayload) -> str:
    """Detects any website URL in the lead message and scrapes live context via Olostep."""
    if not OLOSTEP_API_KEY:
        return ""

     # 1. First try direct URL or corporate email domain
    target_url = find_website_in_message(lead.raw_message)

   
    # 2. If no URL/corporate email exists, build a live web search URL for the inquiry
    if not target_url:
        query = urllib.parse.quote_plus(f"{lead.raw_message[:80]} India price details")
        target_url = f"https://html.duckduckgo.com/html/?q={query}"
    try:
        response = requests.post(
            "https://api.olostep.com/v1/scrapes",
            headers={
                "Authorization": f"Bearer {OLOSTEP_API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                 "url_to_scrape": target_url,
                "formats": ["markdown"]
            },
            timeout=15
        )
        if response.ok:
            data = response.json()
            website_text = data.get("result", {}).get("markdown_content", "")
            if "duckduckgo.com" in target_url:
                return website_text[400:1600].strip()  # Skips top menu, grabs real search results
            return website_text[:1000].strip()

    except Exception as olo_err:
        logger.warning(f"⚠️ Olostep web check skipped for {lead.lead_id}: {olo_err}")
        return ""


# NEW: The AI Brain Function
def analyze_lead_with_ai(lead: LeadPayload, web_info: str = "") -> Optional[AIAnalysis]:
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
    "If Website Info is provided, summarize what the company does in under 12 words in company_summary; otherwise leave it null."
    "If Scraped Website Context is provided and shows the lead is from a legitimate business, enterprise, or high-value buyer, "
    "upgrade urgency_tier to HOT even if their inquiry message is short or casual, and tailor suggested_reply to their industry. "

    )
    user_prompt = (
        f"Source: {lead.source}\n"
        f"Customer Name: {lead.name}\n"
        f"Inquiry: {lead.raw_message}"
        f"Website Info: {web_info if web_info else 'None'}"
    )
    # NEW: Call Gemini with our prompt and force it to return our AIAnalysis Pydantic structure
    candidate_models = [
        "gemini-3.5-flash-lite",
        "gemini-3.5-flash",
    ]

    for model_name in candidate_models:
        try:
            response = ai_client.models.generate_content(
                model=model_name,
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
            logger.warning(f"⚠️ {model_name} busy/unavailable for {lead.lead_id}, switching model... ({ai_err})")
            time.sleep(0.5)

    logger.error(f"❌ All Gemini models busy for {lead.lead_id}, using raw fallback.")
    return None



def send_telegram_alert(payload: LeadPayload, ai_data: Optional[AIAnalysis], web_enriched : bool = False) -> bool:
    """Sends a formatted Markdown message to your Telegram chat via Deadpool."""
    web_badge = "🌐 *Web Context:*  `Enriched via Olostep`\n" if web_enriched else ""
    company_line = (
        f"🏢 *Company Intel:*  {ai_data.company_summary}\n" if (ai_data and ai_data.company_summary) else ""
    )
    if ai_data:
        text = (
            f"⚔️ *DEADPOOL AI ALERT ENGINE* ⚔️\n\n"
            f"🚨 *Urgency:*  `{ai_data.urgency_tier}`\n"
             f"{web_badge}"
            f"{company_line}"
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
        timeout=10
    )
    return response.ok

@app.get("/")
def home():
    return {
        "status": "online",
        "system": "Deadpool Alert Engine",
        "message": "Server is up and listening for incoming events!"
    }

def process_lead_pipeline(payload: LeadPayload):
    """Runs Olostep enrichment, Gemini analysis, and Telegram dispatch in the background."""
    try:
        logger.info(f"🌐 Checking lead {payload.lead_id} for website context via Olostep...")
        website_info = verify_lead_with_olostep(payload)

        logger.info(f"🧠 Analyzing lead {payload.lead_id} with Gemini AI...")
        ai_insights = analyze_lead_with_ai(payload, website_info)

        logger.info(f"🚀 Dispatching alert {payload.lead_id} to Deadpool Telegram channel...")
        success = send_telegram_alert(payload, ai_insights, bool(website_info))

        if success:
            logger.info(f"✅ Successfully dispatched lead {payload.lead_id}!")
        else:
            logger.error(f"⚠️ Telegram rejected message for {payload.lead_id}")

    except Exception as err:
        logger.error(f"❌ Background pipeline failed for lead {payload.lead_id}: {err}")


@app.post("/webhook/alert", status_code=status.HTTP_202_ACCEPTED)
def receive_alert(payload: LeadPayload, background_tasks: BackgroundTasks):
    logger.info(f"📥 Received Webhook Lead ID: {payload.lead_id} from {payload.source} [{payload.name}]")
    background_tasks.add_task(process_lead_pipeline, payload)
    return {
        "status": "accepted",
        "lead_id": payload.lead_id,
        "action": "queued_in_background"
    }