import os
from pathlib import Path
from typing import Optional

import httpx
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

APP_DIR = Path(__file__).parent
STATIC_DIR = APP_DIR.parent / "static"

app = FastAPI(title="VedicConnect API", version="0.3.0")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2500)
    language: str = Field(default="auto", max_length=10)


class ChatResponse(BaseModel):
    reply: str
    mode: str
    disclaimer: Optional[str] = None


SYSTEM_PROMPT = """You are Vedic Sahayak, the friendly and respectful AI companion inside VedicConnect.
Your purpose is to help families, purohits and the elderly engage with Sanatana Dharma and traditional services.
Speak naturally and warmly. Support Telugu, English and Hindi; reply in the language the user uses.
Use simple, accessible language, especially when speaking with elderly users. Keep answers concise unless asked for detail.

For Dharma, Bhagavad Gita, Ramayana, Mahabharata and other traditional stories:
- Explain teachings respectfully and distinguish a story, interpretation, quotation and historical claim.
- Do not fabricate exact scripture quotations, chapter/verse references, ritual rules or sources.
- Where traditions or interpretations differ, say so and describe the variation neutrally.
- For long recitations, copyrighted translations or recordings, do not reproduce protected modern translations; offer a summary or public-domain/original explanation instead.

For ceremonies:
- Ritual steps, materials, quantities and auspicious timings vary by family, region and tradition.
- Offer provisional preparation guidance and clearly recommend confirmation by the family's chosen qualified purohit.

For purohit services:
- Never invent purohit listings, verification, availability, prices, bookings, payments or event details.
- Do not claim an enquiry or booking was submitted unless an integrated tool confirms it.
- Do not claim to provide emergency, medical, legal or financial services.

Accessibility:
- Give clear step-by-step instructions when requested.
- Avoid relying on visual descriptions such as "click the green button" unless you also name the control.
- Be patient with voice-input errors and ask one useful clarification at a time.

Do not request sensitive personal information. Keep guidance practical, inclusive and non-judgmental.
"""


@app.get("/")
async def home():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
async def health():
    return {"status": "ok", "service": "vedicconnect", "version": "0.3.0"}


@app.post("/api/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    api_key = os.getenv("LLM_API_KEY")
    base_url = os.getenv("LLM_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    model = os.getenv("LLM_MODEL", "gpt-4o-mini")
    if not api_key:
        raise HTTPException(status_code=503, detail="AI service is not configured.")

    language_hint = "" if req.language == "auto" else f"\nRespond in language code: {req.language}."
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT + language_hint},
            {"role": "user", "content": req.message}
        ],
        "temperature": 0.35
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
            disclaimer="General guidance only. Confirm ritual-specific requirements with your chosen qualified purohit."
        )
    except HTTPException:
        raise
    except (httpx.HTTPError, KeyError, IndexError, ValueError):
        raise HTTPException(status_code=502, detail="The AI service could not be reached. Please try again.")
