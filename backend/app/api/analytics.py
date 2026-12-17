from fastapi import APIRouter, HTTPException

from app.api.auth import CurrentUser
from app.core.database import Database
from app.models import Execution
from app.services.monitor_service import get_stats, user_executions
from app.services.sync_service import destination_for, dispatch

router = APIRouter()


@router.get("/metrics")
def get_metrics(db: Database, current_user: CurrentUser):
    return get_stats(db, current_user.id)


@router.get("/executions")
def get_executions(db: Database, current_user: CurrentUser):
    return (
        user_executions(db, current_user.id)
        .order_by(Execution.id.desc())
        .limit(50)
        .all()
    )


@router.post("/sync", status_code=202)
def trigger_sync(
    current_user: CurrentUser, source: str = "postgres", destination: str = "sheets"
):
    url = destination_for(current_user.email, "sync")
    payload = {"source": source, "destination": destination}
    code = dispatch(url, payload)
    if code is None or not 200 <= code < 300:
        raise HTTPException(502, "n8n delivery failed")
    return {"status": "accepted", **payload}
