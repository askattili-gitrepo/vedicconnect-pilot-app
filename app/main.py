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


class TTSRequest(BaseModel):
    text: str = Field(min_length=1, max_length=5000)
    language: str = Field(default="te-IN", max_length=10)
    voice: Optional[str] = Field(default=None, max_length=80)


@app.post("/api/tts")
async def text_to_speech(req: TTSRequest):
    """Synthesize speech through Azure Speech; credentials remain server-side."""
    speech_key = os.getenv("AZURE_SPEECH_KEY")
    speech_region = os.getenv("AZURE_SPEECH_REGION")
    if not speech_key or not speech_region:
        raise HTTPException(
            status_code=503,
            detail="Cloud speech is not configured yet. Add AZURE_SPEECH_KEY and AZURE_SPEECH_REGION in Render."
        )

    voice_by_language = {
        "te-IN": "te-IN-ShrutiNeural",
        "hi-IN": "hi-IN-SwaraNeural",
        "en-IN": "en-IN-NeerjaNeural",
    }
    lang = req.language if req.language in voice_by_language else "te-IN"
    allowed_voices = {
        "te-IN": {"te-IN-ShrutiNeural", "te-IN-MohanNeural"},
        "hi-IN": {"hi-IN-SwaraNeural", "hi-IN-MadhurNeural"},
        "en-IN": {"en-IN-NeerjaNeural", "en-IN-PrabhatNeural"},
    }
    voice = req.voice if req.voice in allowed_voices[lang] else voice_by_language[lang]
    import html
    safe_text = html.escape(req.text, quote=False)
    ssml = (
        f'<speak version="1.0" xml:lang="{lang}">'
        f'<voice name="{voice}">{safe_text}</voice></speak>'
    )
    endpoint = f"https://{speech_region}.tts.speech.microsoft.com/cognitiveservices/v1"
    headers = {
        "Ocp-Apim-Subscription-Key": speech_key,
        "X-Microsoft-OutputFormat": "audio-24khz-48kbitrate-mono-mp3",
        "Content-Type": "application/ssml+xml",
        "User-Agent": "VedicConnect",
    }
    try:
        async with httpx.AsyncClient(timeout=35) as client:
            response = await client.post(endpoint, headers=headers, content=ssml.encode("utf-8"))
        if response.status_code >= 400:
            # Do not expose provider response bodies or credentials to the client.
            raise HTTPException(status_code=502, detail=f"Cloud speech provider returned HTTP {response.status_code}. Check the Azure Speech key, region and quota.")
        from fastapi.responses import Response
        return Response(
            content=response.content,
            media_type="audio/mpeg",
            headers={"Cache-Control": "no-store", "X-TTS-Voice": voice},
        )
    except HTTPException:
        raise
    except httpx.HTTPError:
        raise HTTPException(status_code=502, detail="Cloud speech could not be reached. Please try again.")
