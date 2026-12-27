import os, json
from pathlib import Path
from typing import Optional
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
import httpx

APP_DIR = Path(__file__).parent
STATIC_DIR = APP_DIR.parent / "static"

app = FastAPI(title="VedicConnect Pilot API", version="0.2.0")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2500)
    language: str = Field(default="auto", max_length=10)

class ChatResponse(BaseModel):
    reply: str
    mode: str
    disclaimer: Optional[str] = None

SYSTEM_PROMPT = """You are Vedic Sahayak, a respectful, friendly assistant for VedicConnect.
Help ordinary people understand and organise Hindu ceremonies in simple language.
Ask one useful clarification at a time. Do not assume a ceremony's exact ritual steps,
materials, quantities, auspicious timings, or regional practice. Explain that these vary
by family, region and tradition, and recommend confirmation by the user's chosen qualified
purohit. Do not invent purohit listings, availability, prices, bookings, payments or reminders.
You may help draft a preparation plan and a provisional checklist clearly marked for purohit
confirmation. Never claim an action was completed unless an integrated tool confirms it.
Do not provide medical, legal or financial advice. Keep answers concise, warm and practical.
Support Telugu, English and Hindi; respond in the language the user uses where possible."""

@app.get("/")
async def home():
    return FileResponse(STATIC_DIR / "index.html")

@app.get("/health")
async def health():
    return {"status": "ok", "service": "vedicconnect-pilot", "version": "0.2.0"}

@app.post("/api/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    api_key = os.getenv("LLM_API_KEY")
    base_url = os.getenv("LLM_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    model = os.getenv("LLM_MODEL", "gpt-4o-mini")
    if not api_key:
        raise HTTPException(status_code=503, detail="AI service is not configured yet. Add LLM_API_KEY in the hosting environment.")
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": req.message}
        ],
        "temperature": 0.4
    }
    try:
        async with httpx.AsyncClient(timeout=45) as client:
            response = await client.post(
                f"{base_url}/chat/completions",
                headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
                json=payload
            )
        if response.status_code >= 400:
            raise HTTPException(status_code=502, detail=f"AI provider returned HTTP {response.status_code}. Check provider settings.")
        data = response.json()
        reply = data["choices"][0]["message"]["content"]
        return ChatResponse(
            reply=reply,
            mode="live_genai",
            disclaimer="Guidance is general. Confirm ritual-specific requirements with your chosen purohit."
        )
    except HTTPException:
        raise
    except (httpx.HTTPError, KeyError, IndexError, ValueError):
        raise HTTPException(status_code=502, detail="The AI service could not be reached. Please try again.")
