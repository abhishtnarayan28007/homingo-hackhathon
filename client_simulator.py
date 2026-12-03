import requests
import time
import random

API_URL = "http://127.0.0.1:8000/webhook/alert"

SOURCES = [
    "Meta Ad - Noida 3BHK Luxury",
    "Website Contact Form",
    "Google Search Ad - Commercial Office",
    "Instagram Reel Inquiry"
]

SAMPLE_LEADS = [
    {
        "name": "Abhisht Narayan",
        "phone": "+91-9811223344",
        "raw_message": "Hi, looking for a ready-to-move 3BHK in Sector 150 Noida. Budget is around 2.2 Cr, want to visit this Sunday with family."
    },
    {
        "name": "Sneha Kapoor",
        "phone": "+91-9876543210",
        "raw_message": "Bhaiya brochure aur floor plan bhej dena WhatsApp pe, bas rates check kar rahi thi abhi."
    },
    {
        "name": "Kshitij Kumar",
        "phone": "+91-9123456789",
        "raw_message": "Sir any vacancy for digital marketing internship or fresher job in your company? Please share HR email."
    },
    {
        "name": "Rajesh Verma",
        "phone": "+919876543210", 
        "source": "website_form", 
        "raw_message": "नमस्ते, 2BHK फ्लैट की कीमत और EMI की जानकारी चाहिए।"
    },
    {
        "name": "Rudra Pratap Singh",
        "phone": "+91-9988776655",
        "raw_message": "Need 2500 sq ft furnished office space near Sector 62 Metro ASAP. Shifting team next month, call me today."

    },
    {
         "name": "Ananya Sharma",
        "phone": "+91-9876543211",
        "raw_message": "Hi, I'm Ananya from https://example.com looking for bulk office space in Noida"
    },
    {
        "name": "Vikram Malhotra",
        "phone": "+91-9811445566",
        "raw_message": "Hi, I am from https://godrejproperties.com looking for a bulk corporate tie-up for 15 furnished apartments near Sector 150 Noida by next quarter."
    },
    {
        "name": "Ananya Sharma",
        "phone": "+91-9871234560",
        "raw_message": "Hello team, we are expanding operations at https://zomato.com and need a 5000 sq ft commercial hub in Ghaziabad / Noida Expressway ASAP."
    },
    {
        "name": "Rohan Verma",
        "phone": "+91-9910223344",
        "raw_message": "Bhaiya humari company https://boat-lifestyle.com ke liye Noida mein new warehouse aur office space dekh rahe hain, urgent call back chahiye."
    },
    {
        "name": "Abhinandan Mishra",
        "phone": "+91-9811223344",
        "raw_message": "Hi, looking for commercial space near Sector 150 Noida. Help me if you can (my work email is abhinandan@GodrejProperties.com)."
    },
    {
        "name": "Shraddha Kapoor",
        "phone": "+91-9876543210",
        "raw_message": "Hi, my email is sneha.kapoor@gmail.com. Looking for a ready-to-move 3BHK in Sector 150 Noida, budget around 2.2 Cr, want to visit this Sunday."
    }
]

def generate_mock_lead() -> dict:
    """Creates a realistic fake customer lead matching LeadPayload in MAIN.py."""
    lead_id = f"LD-{random.randint(1000, 9999)}"
    source = random.choice(SOURCES)
    customer = random.choice(SAMPLE_LEADS)

    return {
        "lead_id": lead_id,
        "name": customer["name"],
        "phone": customer["phone"],
        "source": source,
        "raw_message": customer["raw_message"]
    }

def start_simulation(num_leads: int = 5, delay_seconds: int = 4):
    """Fires mock customer leads to the Deadpool AI Alert Engine."""
    print(f"🚀 Starting Lead Simulation ({num_leads} leads) -> {API_URL}\n")

    for i in range(1, num_leads + 1):
        lead_data = generate_mock_lead()
        print(f"[{i}/{num_leads}] Sending {lead_data['lead_id']} | {lead_data['name']} ({lead_data['source']})...")

        try:
            response = requests.post(API_URL, json=lead_data, timeout=30)
            
            if response.ok:
                result = response.json()
                print(f"   ✅ Delivered! Server replied: {result}\n")
            else:
                print(f"   ⚠️ Server rejected ({response.status_code}): {response.text}\n")

        except requests.exceptions.ConnectionError:
                print("   ❌ Connection Failed! Is your uvicorn server running in another terminal?\n")
                break
        except requests.exceptions.RequestException as e:
                print(f"   ❌ Request Exception: {e}\n")
                

        if i < num_leads:
            time.sleep(delay_seconds)

    print("🏁 Simulation complete!")

if __name__ == "__main__":
    start_simulation(num_leads=5, delay_seconds=4)