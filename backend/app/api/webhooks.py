import hmac
from typing import Annotated

from fastapi import APIRouter, Depends, Header, HTTPException, Request

from app.core.config import settings
from app.core.database import Database
from app.models import Webhook

router = APIRouter()


def signature(message: bytes) -> str:
    if not settings.WEBHOOK_SECRET:
        raise HTTPException(503, "Webhooks are disabled")
    key = settings.WEBHOOK_SECRET.get_secret_value().encode()
    return "sha256=" + hmac.digest(key, message, "sha256").hex()


async def verify_delivery(
    request: Request, token: str, x_signature: Annotated[str, Header()] = ""
):
    expected = signature(token.encode() + b"." + await request.body())
    if not hmac.compare_digest(expected.encode(), x_signature.encode()):
        raise HTTPException(401, "Invalid webhook signature")


def receipt(delivery_id: int) -> str:
    return signature(f"receipt:{delivery_id}".encode())


@router.post("/incoming/{token}", dependencies=[Depends(verify_delivery)])
def trigger_webhook(token: str, payload: dict, db: Database):
    webhook = Webhook(endpoint=token, payload=payload, status_code=200)
    db.add(webhook)
    db.flush()
    delivery_id = webhook.id
    db.commit()
    return {"status": "received", "id": delivery_id, "receipt": receipt(delivery_id)}


@router.get("/status/{id}")
def webhook_status(id: int, db: Database, x_receipt: Annotated[str, Header()] = ""):
    if not hmac.compare_digest(receipt(id).encode(), x_receipt.encode()):
        raise HTTPException(401, "Invalid webhook receipt")
    webhook = db.get(Webhook, id)
    if not webhook:
        raise HTTPException(404, "Webhook not found")
    return {"id": webhook.id, "status": "received", "status_code": webhook.status_code}
