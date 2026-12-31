# Brand configuration

The pilot uses a central brand configuration so public identity can evolve without
renaming internal services, database objects, or infrastructure identifiers.

## Source of truth

- `app/config/brand.json`: non-secret defaults for brand and notification presentation.
- `app/brand.py`: loads defaults and applies supported environment overrides.
- `GET /api/brand`: exposes only public brand fields and email-notification readiness.
- `static/brand.js`: applies the public brand identity to the homepage, admin dashboard,
  and subscriber-review page. If the endpoint is unavailable, the existing static UI remains usable.

## Current brand profile

- Public brand: Dharma-Setu
- Assistant: Vedic Sahayak
- Legacy display name: VedicConnect
- Internal application identifier: vedicconnect-pilot (intentionally retained)
- Environment: pilot

The domain, logo and support email are intentionally unset until the owner confirms
the registered domain and supplies approved brand assets and sender details.

## Email notification placeholder

Email notification is intentionally disabled until sender/provider details are supplied.
Do not add credentials to this file or commit secrets.

Reserved environment variables for the future notification identity:

- `NOTIFICATION_EMAIL_ENABLED=false`
- `NOTIFICATION_EMAIL_PROVIDER=`
- `NOTIFICATION_FROM_NAME=Dharma-Setu`
- `NOTIFICATION_FROM_EMAIL=`
- `NOTIFICATION_REPLY_TO=`

Existing SMTP transport settings remain separate and are not changed by this brand
abstraction work. Once the owner confirms the mail provider and sender address, the
registration and membership notification templates can be aligned with that identity.

## Safety and compatibility

- Do not rename PostgreSQL tables, columns, existing member records, or historical
  registration references as part of a brand change.
- Do not rename Render service identifiers or GitHub repository until separately approved.
- Keep secrets (SMTP password, API keys, database URL) in Render environment variables.
- Treat the public brand endpoint as presentation metadata only; never expose secrets.
