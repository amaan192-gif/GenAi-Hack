import os
from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from dotenv import load_dotenv

# Import the AI functions we wrote in the other file
from app.ai_services import generate_brand_details, generate_logo

load_dotenv()

app = FastAPI(title="BizForge Branding Suite")

app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")

@app.get("/")
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/generate")
async def generate_brand(idea: str = Form(...)): # <--- The variable 'idea' is defined here
    # 1. Get Brand Names and Visual Prompt from Gemini
    brand_data = await generate_brand_details(idea)
    
    # 2. Generate a Logo based on Gemini's visual prompt
    logo_filename = f"logo_{os.urandom(4).hex()}.png"
    logo_url = await generate_logo(brand_data['logo_prompt'], logo_filename)
    
    # 3. Build the HTML result
    names_html = "".join([f"<li class='bg-slate-600 p-2 rounded mb-2'>✨ {name}</li>" for name in brand_data['names']])
    
    html_content = f"""
    <div class="p-6 bg-slate-700 rounded-xl border border-orange-500/30">
        <div class="flex flex-col md:flex-row gap-6">
            <div class="flex-1">
                <h2 class="text-2xl font-bold text-orange-400 mb-4">Identity Forged</h2>
                <ul class="text-slate-200 mb-4">{names_html}</ul>
                <p class="text-orange-300 italic">"{brand_data['tagline']}"</p>
            </div>
            <div class="w-full md:w-48">
                <img src="{logo_url}" class="w-full rounded-lg shadow-lg border border-slate-600 bg-white p-2">
            </div>
        </div>
    </div>
    """
    return HTMLResponse(content=html_content)