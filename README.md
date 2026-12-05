# ⚔️ Deadpool AI Alert Engine — Autonomous B2B Lead Enrichment & Instant Dispatch Pipeline

**Deadpool AI Alert Engine** is an asynchronous, real-time lead intelligence and instant alert system built for Indian B2B sales teams, real estate agencies, and high-ticket service businesses.

Instead of letting hot leads sit unanswered in CRM dashboards for hours, incoming webhook inquiries are enriched with live web intelligence via **OLOSTEP**, scored and translated (English, Hinglish, and Hindi) via **Google Gemini**, and dispatched to sales teams on **Telegram** in seconds.

---

## 🏗️ System Architecture & Pipeline Flow

```text
Incoming Lead (Meta Ads / Website Form / Simulator)
        │
        ▼
[ FastAPI Webhook (/webhook/alert) ] ──► Instant HTTP 202 Accepted (<50ms, Zero Timeout Risk)
        │
        ▼ (Asynchronous BackgroundTasks)
[ 3-Path Olostep Live Web Enrichment (/v1/scrapes) ]
   ├── Path 1: Direct Website URL (https://... / www....)
   ├── Path 2: Corporate Email Domain (@company.com, filtering @gmail/@yahoo)
   └── Path 3: Live Market Rate Search Fallback (DuckDuckGo HTML)
        │
        ▼
[ Google Gemini Structured Output + Multi-Model Failover ]
   ├── Detects Language/Script (English / Hinglish / Hindi Devanagari)
   ├── Upgrades Urgency to HOT if Olostep verifies an enterprise/high-value buyer
   ├── Generates 1-line Company Intel summary
   └── Crafts ready-to-copy WhatsApp reply in the customer's exact language
        │
        ▼
[ Telegram Bot API Dispatch ] ──► Instant mobile alert with Urgency, Company Intel & Reply
```

---

## 🎯 Why This Matters (The Problem We Solve)

| Traditional Lead Handling | Deadpool AI Alert Engine |
| :--- | :--- |
| Leads sit unread in CRM dashboards for 2–6 hours while competitors close the deal. | Instant Telegram mobile dispatch in **under 5 seconds** with `<50ms` webhook acknowledgement. |
| Sales reps see only a name and phone number—missing high-value corporate buyers. | **Olostep** scrapes the buyer's company website or email domain live and upgrades enterprise leads to **`HOT`**. |
| Generic English templates fail on Indian Meta/WhatsApp inquiries written in Hinglish or Hindi. | **Google Gemini** detects **English, Hinglish, or Hindi** and writes a ready-to-copy WhatsApp opener in the exact matching script. |
| Single-model API spikes (`503`) silently drop customer inquiries. | **Multi-model failover + graceful raw fallback** guarantees 100% lead delivery even during peak outages. |

---

## ✨ Key Engineering Highlights

- **Non-Blocking Webhook Architecture (`202 Accepted`):** Uses FastAPI `BackgroundTasks` to acknowledge incoming leads immediately while running web scraping and LLM inference asynchronously.
- **3-Path Creative Olostep Integration:**
  1. **Direct URL Scraping:** Extracts website links directly from messy customer inquiries.
  2. **Corporate Email Domain Extraction:** Automatically converts business emails (e.g., `abhinandan@GodrejProperties.com`) into live company scrapes while filtering out consumer domains (`gmail.com`, `yahoo.com`, `outlook.com`).
  3. **Live Market Fallback:** Queries live Indian pricing/locality context when a lead includes neither a URL nor a corporate email.
- **Closed-Loop Urgency Boosting:** Live scraped company context directly informs Gemini's urgency scoring—automatically elevating brief inquiries from verified enterprises to **`HOT`**.
- **Multi-Model Gemini Failover:** Rotates across `gemini-3.5-flash-lite` and `gemini-3.5-flash` with strict Pydantic structured outputs (`AIAnalysis`) to handle peak API traffic without dropping leads.
- **Native Indian Multilingual Support:** Accurately distinguishes between **English**, **Hinglish** (Romanized Hindi), and **Hindi** (Devanagari) and drafts culturally natural WhatsApp opening replies.

---

## 🛠️ Tech Stack

- **Backend Framework:** FastAPI, Uvicorn, Pydantic
- **Live Web Data Infrastructure:** Olostep REST API (`/v1/scrapes`)
- **AI Reasoning & Structured Outputs:** Google GenAI SDK (`gemini-3.5-flash-lite`, `gemini-3.5-flash`)
- **Instant Delivery:** Telegram Bot API
- **Language:** Python 3.14

---

## 📂 Project Structure

```text
homingo-hackhathon/
├── main.py                # FastAPI webhook server, 3-path Olostep enrichment, Gemini triage & Telegram dispatch
├── client_simulator.py    # Automated test runner firing 5 realistic leads (Hinglish URL, B2B domain, Gmail, Hindi, Spam)
├── requirements.txt       # Pinned Python dependencies for reproducible setup
└── .gitignore             # Excludes virtual environments, .env API keys, and local runtime logs
├── assets/                # Live Telegram mobile alert screenshots
```

---

## 🚀 Local Setup & Testing

### 1. Clone & Install Dependencies
```bash
git clone https://github.com/abhishtnaryan28007/homingo-hackhathon.git
cd homingo-hackhathon
python -m venv venv

# Activate virtual environment:
# Windows: venv\Scripts\activate | macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure Environment Variables
Create a `.env` file in the project root (`homingo-hackhathon/.env`):
```env
GEMINI_API_KEY=your_google_gemini_api_key
OLOSTEP_API_KEY=your_olostep_api_key
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
TELEGRAM_CHAT_ID=your_telegram_chat_id
```

### 3. Run the Server & Lead Simulator
Start the FastAPI server in **Terminal 1**:
```bash
python -m uvicorn main:app --reload
```

Fire the 5 realistic test leads in **Terminal 2**:
```bash
python client_simulator.py
```

---

## 📱 Live Telegram Alert Outputs & Pipeline Proof

Each scenario below demonstrates a distinct path of the **Deadpool AI Alert Engine** running live in production:

| Telegram Alert Screenshot | Pipeline Path & Technical Breakdown |
| :--- | :--- |
| <img src="assets/assets1_direct_url_zomato.jpg" width="300" alt="Direct URL Enrichment via Olostep"> | **1. Direct URL Extraction (`https://zomato.com`)**<br><br>• **Trigger:** Customer mentions `https://zomato.com` inside an urgent commercial inquiry.<br>• **Olostep Action:** Detects the URL, scrapes live company context via `/v1/scrapes`, and extracts *"India's leading food delivery and restaurant discovery platform."*<br>• **Gemini Triage:** Auto-elevates urgency to **`HOT`** and drafts a tailored commercial hub response for Ghaziabad / Noida Expressway. |
| <img src="assets/assets2_corporate_email_godrej.jpg" width="300" alt="Corporate Email Domain Enrichment"> | **2. Corporate Email Domain Lookup (`@GodrejProperties.com`)**<br><br>• **Trigger:** Lead includes no website link, only a work email (`abhinandan@GodrejProperties.com`).<br>• **Olostep Action:** Strips consumer domains, isolates `GodrejProperties.com`, and scrapes live company intelligence.<br>• **Gemini Triage:** Recognizes a Tier-1 enterprise real estate buyer, upgrades priority to **`HOT`**, and generates a customized Sector 150 Noida callback opener. |
| <img src="assets/assets3_hindi_market_fallback.jpg" width="300" alt="Hindi Devanagari & Market Rate Fallback"> | **3. Native Hindi Script + Live Market Fallback**<br><br>• **Trigger:** Buyer writes in Hindi Devanagari (`"नमस्ते, 2BHK फ्लैट की कीमत..."`) with no URL or corporate email.<br>• **Olostep Action:** Runs the live market-rate search fallback to inject local residential context.<br>• **Gemini Triage:** Accurately detects **Hindi** script, extracts 2BHK pricing/EMI intent, and drafts a natural, polite Hindi reply (`"नमस्ते राजेश जी..."`). |
| <img src="assets/assets4_raw_fallback_resilience.jpg" width="300" alt="Graceful Raw Fallback Resilience"> | **4. Zero-Drop Graceful Raw Fallback (`503` Resilience)**<br><br>• **Trigger:** Simulated upstream LLM outage / rate-limit spike.<br>• **Pipeline Action:** Instead of silently dropping the webhook or crashing the worker, the engine triggers `DEADPOOL ALERT ENGINE (Raw Fallback)` and immediately delivers the raw customer contact details to Telegram.<br>• **Impact:** Guarantees **100% lead delivery** even during peak API downtime. |

## 📈 Real-World Use Cases & Future Roadmap

- **Target Industries:** Indian Real Estate Agencies, B2B SaaS & Enterprise Sales, High-Ticket Clinics, and Interior Design Studios.
- **Upcoming Enhancements:**
  - Two-way Telegram inline buttons (`[✅ Claim Lead]` / `[📞 Mark Called]`) to prevent duplicate follow-ups across sales teams.
  - Direct Google Sheets / HubSpot CRM sync alongside instant Telegram alerts.
  - Custom inventory catalog lookup (`knowledge_base.json`) for real-time unit pricing and availability replies.
