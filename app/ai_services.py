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
HF_API_URL = f"https://router.huggingface.co/hf-inference/models/{SD_MODEL}"

groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))

async def generate_brand_details(user_idea: str):
    # Try Gemini first as it was previously requested/configured
    try:
        response = client.models.generate_content(
            model="gemini-2.0-flash",
            contents=f"You are a branding expert. Return ONLY JSON with 'names' (list of 3), 'tagline', 'visual_vibe', 'logo_prompt'. Brand Idea: {user_idea}",
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
            ),
        )
        return json.loads(response.text)
    except Exception as gemini_e:
        print(f"Gemini quota reached or error: {gemini_e}")
        print("Falling back to Groq...")
        # Fallback to Groq if Gemini fails
        try:
            # Using a highly stable Groq model ID
            completion = groq_client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[
                    {"role": "system", "content": "You are a branding expert. Return ONLY JSON with 'names', 'tagline', 'visual_vibe', 'logo_prompt'."},
                    {"role": "user", "content": f"Brand Idea: {user_idea}"}
                ],
                response_format={"type": "json_object"}
            )
            return json.loads(completion.choices[0].message.content)
        except Exception as groq_e:
            print(f"Groq Error: {groq_e}")
            return {
                "names": [f"{user_idea} Studio", f"{user_idea} Co", f"Pure {user_idea}"],
                "tagline": "Simplifying your vision",
                "visual_vibe": "Minimalist and modern",
                "logo_prompt": f"A sleek, minimalist logo for a company called {user_idea}"
            }

async def generate_logo(prompt: str, filename: str):
    """Calls Hugging Face to generate a logo and saves it to app/static/logos."""
    headers = {"Authorization": f"Bearer {HF_TOKEN}"}
    
    # Ensure the directory exists
    os.makedirs("app/static/logos", exist_ok=True)
    save_path = os.path.join("app", "static", "logos", filename)
    
    async with httpx.AsyncClient() as http_client:
        try:
            response = await http_client.post(
                HF_API_URL,
                headers=headers,
                json={"inputs": prompt},
                timeout=60.0
            )
            
            if response.status_code == 200:
                with open(save_path, "wb") as f:
                    f.write(response.content)
                return f"/static/logos/{filename}"
            else:
                print(f"Hugging Face Error: {response.status_code} - {response.text}")
        except Exception as e:
            print(f"Error generating logo: {e}")
            
        return "/static/placeholder_logo.png"