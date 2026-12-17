import httpx
from fastapi import HTTPException

from app.core.config import settings


def destination_for(email: str, target: str) -> str:
    # Only operators can choose actual URLs. Workflow input selects a local alias.
    url = settings.N8N_WEBHOOKS.get(email, {}).get(target)
    if not url:
        raise HTTPException(422, "No n8n destination configured for this target")
    return str(url)


def dispatch(url: str, payload: dict) -> int | None:
    """Return only the HTTP status. Keep credentials and response bodies out of logs."""
    try:
        with httpx.stream(
            "POST",
            url,
            json=payload,
            timeout=10,
            follow_redirects=False,
            trust_env=False,
        ) as response:
            return response.status_code
    except httpx.RequestError:
        return None
