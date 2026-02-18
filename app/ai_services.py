import os
import base64
import json
from google import genai
from groq import Groq
from google.genai import types
import httpx
from dotenv import load_dotenv

load_dotenv()

# Setup Gemini Client
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# Hugging Face Settings
HF_TOKEN = os.getenv("HF_API_KEY")
SD_MODEL = "stabilityai/stable-diffusion-xl-base-1.0"
HF_API_URL = f"https://api-inference.huggingface.co/models/{SD_MODEL}"

groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))

async def generate_brand_details(user_idea: str):
    try:
        # Groq uses Llama 3 - excellent for JSON
        completion = groq_client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "You are a branding expert. Return ONLY JSON with 'names', 'tagline', 'visual_vibe', 'logo_prompt'."},
                {"role": "user", "content": f"Brand Idea: {user_idea}"}
            ],
            response_format={"type": "json_object"} # Forces JSON mode
        )
        return json.loads(completion.choices[0].message.content)
    except Exception as e:
        print(f"Groq Error: {e}")
        return {"names": ["Fallback"], "tagline": "Offline", "visual_vibe": "N/A", "logo_prompt": "minimalist logo"}

async def generate_logo(prompt: str, filename: str):
    """Calls Hugging Face to generate a logo and saves it to static/logos."""
    headers = {"Authorization": f"Bearer {HF_TOKEN}"}
    
    async with httpx.AsyncClient() as http_client:
        response = await http_client.post(
            HF_API_URL,
            headers=headers,
            json={"inputs": prompt},
            timeout=60.0
        )
        
        if response.status_code == 200:
            return f"/static/logos/{filename}"
        return "/static/placeholder_logo.png" # <--- Never return None!