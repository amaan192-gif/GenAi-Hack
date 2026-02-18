import requests
import os
from dotenv import load_dotenv

load_dotenv()

# 1. Configuration
API_TOKEN = os.getenv("HF_API_KEY")
# NEW 2026 ROUTER URL
API_URL = "https://router.huggingface.co/hf-inference/models/stabilityai/stable-diffusion-xl-base-1.0"
headers = {"Authorization": f"Bearer {API_TOKEN}"}

def query(payload):
    print(f"🚀 Sending request to: {API_URL}")
    response = requests.post(API_URL, headers=headers, json=payload)
    return response

# 2. The Test
prompt = "A sustainable tech startup that uses drones to plant trees in deforested areas. The vibe is high-tech but grounded in nature."
print(f"🎨 Testing prompt: '{prompt}'")

response = query({"inputs": prompt})

# 3. Success Check
if response.status_code == 200:
    print("✅ SUCCESS! API is working.")
    with open("test_logo.png", "wb") as f:
        f.write(response.content)
    print("📂 Saved test image to 'test_logo.png'. Check your folder!")
elif response.status_code == 410:
    print("❌ ERROR 410: The URL is deprecated. Ensure you are using 'router.huggingface.co'.")
elif response.status_code == 401:
    print("❌ ERROR 401: Invalid API Key. Check your .env file.")
elif response.status_code == 503:
    print("⏳ ERROR 503: Model is loading. Wait 30 seconds and try again.")
else:
    print(f"❌ ERROR {response.status_code}: {response.text}")