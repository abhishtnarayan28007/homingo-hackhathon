# ⚔️ Deadpool AI Alert Engine — Autonomous B2B Lead Enrichment & Instant Dispatch Pipeline

**Deadpool AI Alert Engine** is an asynchronous, real-time lead intelligence and instant alert system built for Indian B2B sales teams, real estate agencies, and high-ticket service businesses.

Instead of letting hot leads sit unanswered in CRM dashboards for hours, incoming webhook inquiries are enriched with live web intelligence via **Olostep**, scored and translated (English, Hinglish, and Hindi) via **Google Gemini**, and dispatched to sales teams on **Telegram** in seconds.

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

## 🎯 Why This Matters (The Problem We Solve)

| Traditional Lead Handling | Deadpool AI Alert Engine |
| :--- | :--- |
| Leads sit unread in CRM dashboards for 2–6 hours while competitors close the deal. | Instant Telegram mobile dispatch in **under 5 seconds** with `<50ms` webhook acknowledgement. |
| Sales reps see only a name and phone number—missing high-value corporate buyers. | **Olostep** scrapes the buyer's company website or email domain live and upgrades enterprise leads to **`HOT`**. |
| Generic English templates fail on Indian Meta/WhatsApp inquiries written in Hinglish or Hindi. | **Google Gemini** detects **English, Hinglish, or Hindi** and writes a ready-to-copy WhatsApp opener in the exact matching script. |
| Single-model API spikes (`503`) silently drop customer inquiries. | **Multi-model failover + graceful raw fallback** guarantees 100% lead delivery even during peak outages. |


## ✨ Key Engineering Highlights

* **Non-Blocking Webhook Architecture (`202 Accepted`):** Uses FastAPI `BackgroundTasks` to acknowledge incoming leads immediately while running web scraping and LLM inference asynchronously.
* **3-Path Creative Olostep Integration:**
  1. **Direct URL Scraping:** Extracts website links directly from messy customer inquiries.
  2. **Corporate Email Domain Extraction:** Automatically converts business emails (e.g., `abhinandan@GodrejProperties.com`) into live company scrapes while filtering out consumer domains (`gmail.com`, `yahoo.com`, `outlook.com`).
  3. **Live Market Fallback:** Queries live Indian pricing/locality context when a lead includes neither a URL nor a corporate email.
* **Closed-Loop Urgency Boosting:** Live scraped company context directly informs Gemini's urgency scoring—automatically elevating brief inquiries from verified enterprises to **`HOT`**.
* **Multi-Model Gemini Failover:** Rotates across `gemini-3.5-flash-lite` and `gemini-3.5-flash` with strict Pydantic structured outputs (`AIAnalysis`) to handle peak API traffic without dropping leads.
* **Native Indian Multilingual Support:** Accurately distinguishes between **English**, **Hinglish** (Romanized Hindi), and **Hindi** (Devanagari) and drafts culturally natural WhatsApp opening replies.

---

## 🛠️ Tech Stack

* **Backend Framework:** FastAPI, Uvicorn, Pydantic
* **Live Web Data Infrastructure:** Olostep REST API (`/v1/scrapes`)
* **AI Reasoning & Structured Outputs:** Google GenAI SDK (`gemini-3.5-flash-lite`, `gemini-3.5-flash`)
* **Instant Delivery:** Telegram Bot API
* **Language:** Python 3.14

## 📈 Real-World Use Cases & Future Roadmap

* **Target Industries:** Indian Real Estate Agencies, B2B SaaS & Enterprise Sales, High-Ticket Clinics, and Interior Design Studios.
* **Upcoming Enhancements:**
  * Two-way Telegram inline buttons (`[✅ Claim Lead]` / `[📞 Mark Called]`) to prevent duplicate follow-ups across sales teams.
  * Direct Google Sheets / HubSpot CRM sync alongside instant Telegram alerts.
  * Custom inventory catalog lookup (`knowledge_base.json`) for real-time unit pricing and availability replies.

