import os

import httpx
import pytest
from sqlalchemy import create_engine

# Never connect to a developer's database or configured automation services.
os.environ.update(
    DATABASE_URL="sqlite://",
    SECRET_KEY="test-only-key-" * 4,
    WEBHOOK_SECRET="test-webhook-" * 4,
    N8N_WEBHOOKS='{"alice@example.com":{"alerts":"https://example.test/alerts","sync":"https://example.test/sync"}}',
    CORS_ORIGINS="[]",
    ACCESS_TOKEN_EXPIRE_MINUTES="30",
)


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture
def database(tmp_path, monkeypatch):
    from app import main
    from app.core.database import SessionLocal

    engine = create_engine(f"sqlite:///{tmp_path / 'api.sqlite3'}")
    monkeypatch.setattr(main, "engine", engine)
    SessionLocal.configure(bind=engine)
    try:
        yield engine
    finally:
        SessionLocal.configure(bind=None)
        engine.dispose()


@pytest.fixture
async def client(database):
    from app.api.auth import hasher
    from app.core.database import SessionLocal
    from app.main import app
    from app.models import User

    async with app.router.lifespan_context(app):
        with SessionLocal.begin() as db:
            password_hash = hasher.hash("test password")
            for email in ("alice@example.com", "bob@example.com"):
                db.add(User(email=email, hashed_password=password_hash))
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://test"
        ) as api:
            yield api
