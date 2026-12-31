"""Central brand and notification configuration for Dharma-Setu.

Public brand values may be returned by /api/brand. Secrets and SMTP credentials
must remain environment variables and are never exposed by this module.
"""
import json
import os
from pathlib import Path
from typing import Any

_CONFIG_PATH = Path(__file__).resolve().parent / "config" / "brand.json"

_DEFAULTS: dict[str, Any] = {
    "brand": {
        "name": "Dharma-Setu",
        "native_name": "धर्मसेतु",
        "tagline": "Bridging Tradition. Connecting Generations. Empowering Communities.",
        "description": "An AI-powered ecosystem for Sanatana Dharma.",
        "assistant_name": "Vedic Sahayak",
        "legacy_name": "VedicConnect",
        "logo_path": "/static/images/vedicconnect-logo.webp",
        "public_base_url": "",
        "support_email": "",
    },
    "application": {"internal_name": "vedicconnect-pilot", "environment": "pilot"},
    "notifications": {
        "email": {
            "enabled": False,
            "provider": "",
            "from_name": "Dharma-Setu",
            "from_email": "",
            "reply_to": "",
            "configuration_status": "pending_user_details",
        }
    },
}


def get_brand_config() -> dict[str, Any]:
    """Load safe public configuration, with environment overrides."""
    config = json.loads(json.dumps(_DEFAULTS))
    try:
        if _CONFIG_PATH.exists():
            with _CONFIG_PATH.open("r", encoding="utf-8") as handle:
                supplied = json.load(handle)
            for section in ("brand", "application", "notifications"):
                if isinstance(supplied.get(section), dict):
                    config[section].update(supplied[section])
            if isinstance(supplied.get("notifications", {}).get("email"), dict):
                config["notifications"]["email"].update(supplied["notifications"]["email"])
    except (OSError, json.JSONDecodeError) as exc:
        raise RuntimeError("Brand configuration is invalid; check app/config/brand.json.") from exc

    env_map = {
        "BRAND_NAME": ("brand", "name"),
        "BRAND_NATIVE_NAME": ("brand", "native_name"),
        "BRAND_TAGLINE": ("brand", "tagline"),
        "BRAND_DESCRIPTION": ("brand", "description"),
        "ASSISTANT_NAME": ("brand", "assistant_name"),
        "BRAND_LOGO_PATH": ("brand", "logo_path"),
        "PUBLIC_BASE_URL": ("brand", "public_base_url"),
        "SUPPORT_EMAIL": ("brand", "support_email"),
        "APP_ENVIRONMENT": ("application", "environment"),
        "NOTIFICATION_FROM_NAME": ("notifications", "email", "from_name"),
        "NOTIFICATION_FROM_EMAIL": ("notifications", "email", "from_email"),
        "NOTIFICATION_REPLY_TO": ("notifications", "email", "reply_to"),
        "NOTIFICATION_EMAIL_PROVIDER": ("notifications", "email", "provider"),
    }
    for env_name, keys in env_map.items():
        value = os.getenv(env_name)
        if value:
            target = config
            for key in keys[:-1]:
                target = target[key]
            target[keys[-1]] = value

    # Email remains disabled until the owner supplies and verifies the sender details.
    config["notifications"]["email"]["enabled"] = (
        os.getenv("NOTIFICATION_EMAIL_ENABLED", "").strip().lower() == "true"
        and bool(config["notifications"]["email"].get("from_email"))
    )
    config["notifications"]["email"]["configuration_status"] = (
        "configured" if config["notifications"]["email"]["enabled"] else "pending_user_details"
    )
    return config


def get_public_brand_config() -> dict[str, Any]:
    """Return only non-secret presentation and notification status fields."""
    config = get_brand_config()
    email = config["notifications"]["email"]
    return {
        "brand": config["brand"],
        "application": {"environment": config["application"]["environment"]},
        "notifications": {
            "email": {
                "enabled": email["enabled"],
                "from_name": email["from_name"],
                "configuration_status": email["configuration_status"],
            }
        },
    }
