import os
import logging
import re
import secrets
from pathlib import Path
from typing import Optional

import httpx
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from datetime import date, datetime, timedelta, timezone
from sqlalchemy import Boolean, Date, DateTime, ForeignKey, String, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

logger = logging.getLogger("vedicconnect.tts")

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
    speech_region = os.getenv("AZURE_SPEECH_REGION", "").strip().lower()
    if not speech_key or not speech_region:
        raise HTTPException(
            status_code=503,
            detail="Cloud speech is not configured yet. Add AZURE_SPEECH_KEY and AZURE_SPEECH_REGION in Render."
        )

    if not re.fullmatch(r"[a-z0-9]+", speech_region):
        raise HTTPException(status_code=503, detail="Azure Speech region is missing or malformed. Use the region identifier from Azure, such as centralindia.")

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
            logger.warning("Azure TTS returned HTTP %s for region %s", response.status_code, speech_region)
            if response.status_code in (401, 403):
                detail = "Azure rejected the Speech credentials. Verify that the key belongs to this Speech resource and matches its region."
            elif response.status_code == 404:
                detail = "Azure Speech endpoint was not found. Verify the AZURE_SPEECH_REGION value against the Azure resource."
            elif response.status_code == 429:
                detail = "Azure Speech quota or rate limit was reached. Check the resource quota and billing tier."
            else:
                detail = f"Azure Speech returned HTTP {response.status_code}. Check the Azure resource, region and service status."
            raise HTTPException(status_code=502, detail=detail)
        from fastapi.responses import Response
        return Response(
            content=response.content,
            media_type="audio/mpeg",
            headers={"Cache-Control": "no-store", "X-TTS-Voice": voice},
        )
    except HTTPException:
        raise
    except httpx.TimeoutException as exc:
        logger.warning("Azure TTS timeout for region %s (%s)", speech_region, type(exc).__name__)
        raise HTTPException(status_code=502, detail="Connection to Azure Speech timed out. Check the region and retry.")
    except httpx.ConnectError as exc:
        logger.warning("Azure TTS connection error for region %s (%s)", speech_region, type(exc).__name__)
        raise HTTPException(status_code=502, detail="Render could not connect to the Azure Speech endpoint. Verify the region identifier and retry.")
    except httpx.RequestError as exc:
        logger.warning("Azure TTS request error for region %s (%s)", speech_region, type(exc).__name__)
        raise HTTPException(status_code=502, detail=f"Azure Speech network request failed ({type(exc).__name__}). Check Render outbound connectivity and the region.")


# Nitya Dharma Welcome: curated content and a provider-neutral Panchang contract.
# Panchang values are deliberately withheld until a licensed Drik provider is configured.
from datetime import date
from zoneinfo import ZoneInfo

class WelcomeRequest(BaseModel):
    language: str = Field(default="auto", max_length=10)
    location: Optional[str] = Field(default=None, max_length=120)

WELCOME_CONTENT = {
    "te": {
        "greeting": "నమస్కారం 🙏",
        "wish": "ఈ రోజు మీకు శాంతి, ఆనందం, ధైర్యం కలగాలని మనస్ఫూర్తిగా కోరుకుంటున్నాము.",
        "verse": "కర్మణ్యేవాధికారస్తే మా ఫలేషు కదాచన।",
        "meaning": "మన చేతిలో ఉన్నది మన కర్తవ్యాన్ని శ్రద్ధగా చేయడం; ఫలితంపై మాత్రమే మనసు నిలపకూడదు.",
        "reference": "భగవద్గీత 2.47",
        "panchang_unavailable": "ఈ ప్రాంతానికి పంచాంగ వివరాలు ప్రస్తుతం అందుబాటులో లేవు."
    },
    "hi": {
        "greeting": "नमस्कार 🙏",
        "wish": "आपका दिन शांति, आनंद और साहस से भरा हो।",
        "verse": "कर्मण्येवाधिकारस्ते मा फलेषु कदाचन।",
        "meaning": "हमारा अधिकार अपने कर्तव्य को पूरी निष्ठा से करने में है, केवल फल पर नहीं।",
        "reference": "भगवद्गीता 2.47",
        "panchang_unavailable": "इस स्थान के लिए पंचांग विवरण अभी उपलब्ध नहीं हैं।"
    },
    "en": {
        "greeting": "Namaskaram 🙏",
        "wish": "May your day be filled with peace, joy and courage.",
        "verse": "Karmaṇy-evādhikāras te mā phaleṣu kadācana.",
        "meaning": "Focus on performing your duty with care; do not make the outcome your sole concern.",
        "reference": "Bhagavad Gita 2.47",
        "panchang_unavailable": "Panchang details are not available for this location yet."
    }
}

@app.post("/api/welcome")
async def nitya_dharma_welcome(req: WelcomeRequest):
    """Return a verified, curated welcome. Never fabricate Panchang values."""
    requested = (req.language or "auto").lower()
    lang = requested if requested in WELCOME_CONTENT else "en"
    today = date.today()
    tz_name = os.getenv("DEFAULT_PANCHANG_TIMEZONE", "Asia/Kolkata")
    try:
        local_today = date.today() if tz_name == "UTC" else __import__("datetime").datetime.now(ZoneInfo(tz_name)).date()
    except Exception:
        local_today = today
    content = WELCOME_CONTENT[lang]
    location = (req.location or "").strip()[:120]
    # A licensed provider adapter will populate this contract after vendor selection
    # and credentials are configured in Render. No guessed or cached stale values.
    panchang = {
        "available": False,
        "location": location or None,
        "date": local_today.isoformat(),
        "source": None,
        "message": content["panchang_unavailable"]
    }
    return {
        "language": lang,
        "greeting": content["greeting"],
        "wish": content["wish"],
        "panchang": panchang,
        "reflection": {
            "text": content["verse"],
            "meaning": content["meaning"],
            "reference": content["reference"],
            "source": "Bhagavad Gita, Chapter 2, Verse 47",
            "translation_note": "Original concise meaning prepared for VedicConnect; not quoted from a modern published translation."
        },
        "spoken_text": " ".join([content["greeting"], content["wish"], content["panchang_unavailable"], content["verse"], content["meaning"], content["reference"]])
    }


# PostgreSQL persistence. The URL is supplied only through the DATABASE_URL secret.
def normalise_database_url(raw_url: str) -> str:
    url = raw_url.strip()
    if url.startswith("postgres://"):
        url = "postgresql+psycopg://" + url[len("postgres://"):]
    elif url.startswith("postgresql://") and "+psycopg" not in url:
        url = "postgresql+psycopg://" + url[len("postgresql://"):]
    return url


DATABASE_URL = os.getenv("DATABASE_URL")
engine = None
SessionLocal = None
if DATABASE_URL:
    engine = create_engine(
        normalise_database_url(DATABASE_URL),
        pool_pre_ping=True,
        pool_size=3,
        max_overflow=2,
        pool_recycle=1800,
    )
    SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


class Member(Base):
    __tablename__ = "members"
    id: Mapped[int] = mapped_column(primary_key=True)
    full_name: Mapped[str] = mapped_column(String(160), nullable=False)
    email: Mapped[Optional[str]] = mapped_column(String(254), unique=True, nullable=True)
    mobile: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    member_type: Mapped[str] = mapped_column(String(40), nullable=False, default="family")
    preferred_language: Mapped[str] = mapped_column(String(8), nullable=False, default="en")
    status: Mapped[str] = mapped_column(String(24), nullable=False, default="active")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))


class Membership(Base):
    __tablename__ = "memberships"
    id: Mapped[int] = mapped_column(primary_key=True)
    member_id: Mapped[int] = mapped_column(ForeignKey("members.id", ondelete="CASCADE"), nullable=False, index=True)
    plan_code: Mapped[str] = mapped_column(String(40), nullable=False, default="founding_complimentary")
    status: Mapped[str] = mapped_column(String(24), nullable=False, default="active")
    starts_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    payment_status: Mapped[str] = mapped_column(String(24), nullable=False, default="not_applicable")


@app.on_event("startup")
def initialise_database():
    if engine is None or SessionLocal is None:
        logger.warning("DATABASE_URL is not configured; database-backed features are unavailable.")
        return
    try:
        Base.metadata.create_all(bind=engine)
        founder_name = os.getenv("FOUNDING_MEMBER_NAME", "Sai Kumar Attili").strip()
        with SessionLocal() as session:
            existing = session.scalar(select(Member).where(Member.full_name == founder_name, Member.member_type == "founding"))
            if existing is None:
                now = datetime.now(timezone.utc)
                member = Member(
                    full_name=founder_name,
                    member_type="founding",
                    preferred_language="en",
                    status="active",
                    created_at=now,
                )
                session.add(member)
                session.flush()
                session.add(Membership(
                    member_id=member.id,
                    plan_code="founding_complimentary",
                    status="active",
                    starts_at=now,
                    expires_at=now + timedelta(days=30),
                    payment_status="not_applicable",
                ))
                session.commit()
    except Exception:
        logger.exception("Database initialisation failed.")
        raise


@app.get("/api/db/health")
def database_health():
    if engine is None:
        raise HTTPException(status_code=503, detail="Database is not configured.")
    try:
        with engine.connect() as connection:
            connection.exec_driver_sql("SELECT 1")
        return {"status": "ok", "database": "connected"}
    except Exception:
        logger.exception("Database health check failed.")
        raise HTTPException(status_code=503, detail="Database connection is unavailable.")


# Public founding-community registration. New applicants remain pending until administrator approval.
from fastapi import Header
from pydantic import field_validator

class RegistrationRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=160)
    email: str = Field(min_length=5, max_length=254)
    mobile: Optional[str] = Field(default=None, max_length=32)
    member_type: str = Field(default="family", max_length=20)
    preferred_language: str = Field(default="en", max_length=8)
    consent: bool

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        value = value.strip().lower()
        if not re.fullmatch(r"[^@\\s]+@[^@\\s]+\\.[^@\\s]+", value):
            raise ValueError("Enter a valid email address.")
        return value

    @field_validator("member_type")
    @classmethod
    def validate_member_type(cls, value: str) -> str:
        if value not in {"family", "purohit", "elderly"}:
            raise ValueError("Choose a valid membership category.")
        return value

    @field_validator("preferred_language")
    @classmethod
    def validate_language(cls, value: str) -> str:
        if value not in {"en", "te", "hi"}:
            raise ValueError("Choose a supported language.")
        return value


@app.post("/api/register", status_code=201)
def register_member(req: RegistrationRequest):
    if not req.consent:
        raise HTTPException(status_code=400, detail="Consent is required to register.")
    if SessionLocal is None:
        raise HTTPException(status_code=503, detail="Registration is temporarily unavailable.")
    with SessionLocal() as session:
        existing = session.scalar(select(Member).where(Member.email == req.email))
        if existing:
            raise HTTPException(status_code=409, detail="This email is already registered. Please contact VedicConnect support.")
        now = datetime.now(timezone.utc)
        member = Member(
            full_name=req.full_name.strip(),
            email=req.email,
            mobile=(req.mobile or "").strip() or None,
            member_type=req.member_type,
            preferred_language=req.preferred_language,
            status="pending",
            created_at=now,
        )
        session.add(member)
        session.flush()
        session.add(Membership(
            member_id=member.id,
            plan_code="founding_complimentary",
            status="pending",
            starts_at=now,
            expires_at=now + timedelta(days=30),
            payment_status="not_applicable",
        ))
        session.commit()
        return {"status": "pending", "message": "Thank you for registering. Your application is awaiting review."}


def require_admin(authorization: Optional[str]) -> None:
    expected = os.getenv("VEDICCONNECT_ADMIN_TOKEN")
    if not expected:
        raise HTTPException(status_code=503, detail="Administrator access is not configured.")
    supplied = authorization or ""
    if not supplied.startswith("Bearer ") or not secrets.compare_digest(supplied[7:], expected):
        raise HTTPException(status_code=401, detail="Administrator authentication required.")


@app.get("/api/admin/members")
def admin_members(authorization: Optional[str] = Header(default=None)):
    require_admin(authorization)
    if SessionLocal is None:
        raise HTTPException(status_code=503, detail="Database is not configured.")
    with SessionLocal() as session:
        rows = session.execute(select(Member).order_by(Member.created_at.desc()).limit(200)).scalars().all()
        return {"members": [{
            "id": row.id, "full_name": row.full_name, "email": row.email,
            "mobile": row.mobile, "member_type": row.member_type,
            "preferred_language": row.preferred_language, "status": row.status,
            "created_at": row.created_at.isoformat()
        } for row in rows]}


@app.post("/api/admin/members/{member_id}/approve")
def approve_member(member_id: int, authorization: Optional[str] = Header(default=None)):
    require_admin(authorization)
    if SessionLocal is None:
        raise HTTPException(status_code=503, detail="Database is not configured.")
    with SessionLocal() as session:
        member = session.get(Member, member_id)
        if member is None:
            raise HTTPException(status_code=404, detail="Member not found.")
        if member.status == "active":
            return {"status": "active", "message": "Member is already active."}
        now = datetime.now(timezone.utc)
        member.status = "active"
        membership = session.scalar(select(Membership).where(Membership.member_id == member.id).order_by(Membership.id.desc()))
        if membership is None:
            membership = Membership(member_id=member.id, plan_code="founding_complimentary", status="active", starts_at=now, expires_at=now + timedelta(days=30), payment_status="not_applicable")
            session.add(membership)
        else:
            membership.status = "active"
            membership.starts_at = now
            membership.expires_at = now + timedelta(days=30)
        session.commit()
        return {"status": "active", "message": "Member approved with 30 days complimentary access."}


@app.get("/admin")
def admin_dashboard_page():
    return FileResponse(STATIC_DIR / "admin.html")


@app.get("/api/admin/dashboard")
def admin_dashboard_data(authorization: Optional[str] = Header(default=None)):
    require_admin(authorization)
    if SessionLocal is None:
        raise HTTPException(status_code=503, detail="Database is not configured.")
    now = datetime.now(timezone.utc)
    with SessionLocal() as session:
        members = session.execute(select(Member).order_by(Member.created_at.desc())).scalars().all()
        memberships = session.execute(select(Membership).order_by(Membership.id.desc())).scalars().all()
        latest_by_member = {}
        for membership in memberships:
            if membership.member_id not in latest_by_member:
                latest_by_member[membership.member_id] = membership

        changed = False
        result = []
        for member in members:
            membership = latest_by_member.get(member.id)
            effective_status = member.status
            if membership and membership.status == "active" and membership.expires_at <= now:
                membership.status = "expired"
                member.status = "expired"
                effective_status = "expired"
                changed = True
            elif membership and membership.status in {"pending", "active", "expired", "rejected"}:
                effective_status = membership.status
            if member.status == "rejected":
                effective_status = "rejected"
            starts_at = membership.starts_at if membership else None
            expires_at = membership.expires_at if membership else None
            days_remaining = None
            if effective_status == "active" and expires_at:
                days_remaining = max(0, (expires_at - now).days)
            result.append({
                "id": member.id,
                "full_name": member.full_name,
                "email": member.email,
                "member_type": member.member_type,
                "preferred_language": member.preferred_language,
                "status": effective_status,
                "created_at": member.created_at.isoformat(),
                "plan_code": membership.plan_code if membership else None,
                "starts_at": starts_at.isoformat() if starts_at else None,
                "expires_at": expires_at.isoformat() if expires_at else None,
                "days_remaining": days_remaining
            })
        if changed:
            session.commit()

        total = len(result)
        pending = sum(1 for x in result if x["status"] == "pending")
        active = sum(1 for x in result if x["status"] == "active")
        expired = sum(1 for x in result if x["status"] == "expired")
        rejected = sum(1 for x in result if x["status"] == "rejected")
        today = now.date()
        analytics = []
        for offset in range(29, -1, -1):
            day = today - timedelta(days=offset)
            count = sum(1 for x in result if datetime.fromisoformat(x["created_at"]).date() == day)
            analytics.append({"date": day.isoformat(), "registrations": count})
        return {
            "summary": {
                "total_registrations": total,
                "pending": pending,
                "active": active,
                "expired": expired,
                "rejected": rejected
            },
            "analytics_30d": analytics,
            "members": result
        }


@app.post("/api/admin/members/{member_id}/reject")
def reject_member(member_id: int, authorization: Optional[str] = Header(default=None)):
    require_admin(authorization)
    if SessionLocal is None:
        raise HTTPException(status_code=503, detail="Database is not configured.")
    with SessionLocal() as session:
        member = session.get(Member, member_id)
        if member is None:
            raise HTTPException(status_code=404, detail="Member not found.")
        if member.status == "active":
            raise HTTPException(status_code=409, detail="An active member cannot be rejected. Expire or revoke access through an authorised membership process.")
        member.status = "rejected"
        membership = session.scalar(
            select(Membership).where(Membership.member_id == member.id).order_by(Membership.id.desc())
        )
        if membership:
            membership.status = "rejected"
        session.commit()
        return {"status": "rejected", "message": "Registration rejected."}
