from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from sqlalchemy import inspect, text
from sqlalchemy.exc import SQLAlchemyError

from app.api import analytics, auth, webhooks, workflows
from app.core.config import settings
from app.core.database import Base, Database, engine
from app.models import Webhook


def initialize_database():
    with engine.begin() as connection:
        Base.metadata.create_all(connection)
        # create_all leaves the original unique endpoint index on existing databases.
        for index in inspect(connection).get_indexes("webhooks"):
            if (
                index["name"] == "ix_webhooks_endpoint"
                and index["unique"]
                and index["column_names"] == ["endpoint"]
            ):
                replacement = next(
                    i for i in Webhook.__table__.indexes if i.name == index["name"]
                )
                replacement.drop(connection)
                replacement.create(connection)


@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_database()
    try:
        yield
    finally:
        engine.dispose()


app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    lifespan=lifespan,
)

if settings.CORS_ORIGINS:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_methods=["GET", "POST", "PUT", "DELETE"],
        allow_headers=["Authorization", "Content-Type", "X-Signature", "X-Receipt"],
    )

app.include_router(auth.router, prefix=f"{settings.API_V1_STR}/auth", tags=["auth"])
app.include_router(
    workflows.router, prefix=f"{settings.API_V1_STR}/workflows", tags=["workflows"]
)
app.include_router(
    analytics.router, prefix=f"{settings.API_V1_STR}/analytics", tags=["analytics"]
)
app.include_router(webhooks.router, prefix="/webhooks", tags=["webhooks"])


@app.get("/")
def read_root():
    return {"message": "Welcome to AI Workflow Automation Platform API"}


@app.get("/health")
def health(db: Database):
    try:
        db.execute(text("SELECT 1"))
    except SQLAlchemyError as exc:
        raise HTTPException(503, "Database unavailable") from exc
    return {"status": "ok", "database": "connected"}


@app.get("/dashboard", include_in_schema=False)
def dashboard():
    return RedirectResponse("/docs")
