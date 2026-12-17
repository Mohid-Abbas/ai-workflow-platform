import hmac
import json
import sys
from contextlib import contextmanager
from datetime import UTC, datetime, timedelta

import httpx
import jwt
import pytest
from sqlalchemy import inspect

from app import create_user
from app.core.config import Settings, settings
from app.core.database import SessionLocal
from app.main import initialize_database
from app.models import Execution, User, Webhook

pytestmark = pytest.mark.anyio
workflows = "/api/v1/workflows/"
analytics = "/api/v1/analytics"
token_url = "/api/v1/auth/token"
workflow = {
    "name": "Alerts",
    "config": {"target": "alerts", "payload": {"priority": "high"}},
}


async def login(client, name="alice"):
    response = await client.post(
        token_url, data={"username": name + "@example.com", "password": "test password"}
    )
    assert response.status_code == 200
    return {"Authorization": "Bearer " + response.json()["access_token"]}


async def test_login_and_revocation(client):
    assert (await client.get("/health")).json()["database"] == "connected"
    for username, password in [("admin", "password"), ("alice@example.com", "wrong")]:
        response = await client.post(
            token_url, data={"username": username, "password": password}
        )
        assert response.status_code == 401
    headers = await login(client)
    key = settings.SECRET_KEY.get_secret_value()
    claims = jwt.decode(headers["Authorization"].split()[1], key, algorithms=["HS256"])
    claims["exp"] = datetime.now(UTC) - timedelta(minutes=1)
    expired = jwt.encode(claims, key, algorithm="HS256")
    for bearer in [
        "Bearer dummy_token",
        f"Bearer {expired}",
        headers["Authorization"] + "x",
    ]:
        assert (
            await client.get(workflows, headers={"Authorization": bearer})
        ).status_code == 401
    with SessionLocal.begin() as db:
        db.get(User, 1).is_active = False
    assert (await client.get(workflows, headers=headers)).status_code == 401


async def test_account_provisioning_and_password_reset(client, database, monkeypatch):
    monkeypatch.setattr(create_user, "engine", database)
    args = ["create_user", "chris@example.com"]
    monkeypatch.setattr(sys, "argv", args)
    monkeypatch.setattr(create_user, "getpass", lambda _: "test password")
    create_user.main()
    headers = await login(client, "chris")
    with pytest.raises(SystemExit):
        create_user.main()
    monkeypatch.setattr(sys, "argv", [*args, "--reset"])
    monkeypatch.setattr(create_user, "getpass", lambda _: "new password")
    create_user.main()
    assert (await client.get(workflows, headers=headers)).status_code == 401
    result = await client.post(
        token_url, data={"username": args[1], "password": "new password"}
    )
    assert result.status_code == 200


async def test_owner_isolation_and_history(client):
    alice, bob = await login(client), await login(client, "bob")
    result = (await client.post(workflows, headers=alice, json=workflow)).json()
    path = workflows + str(result["id"])
    assert (await client.get(workflows, headers=bob)).json() == []
    assert (await client.get(path, headers=bob)).status_code == 404
    assert (await client.post(path + "/execute", headers=bob)).status_code == 404
    assert (await client.put(path, headers=bob, json=workflow)).status_code == 404
    assert (await client.delete(path, headers=bob)).status_code == 404
    changed = {**workflow, "name": "Updated"}
    assert (await client.put(path, headers=alice, json=changed)).json()[
        "name"
    ] == "Updated"
    with SessionLocal.begin() as db:
        for state in ("success", "failed", "running"):
            db.add(Execution(workflow_id=result["id"], status=state))
    for route in ("/metrics", "/executions"):
        assert (await client.get(analytics + route)).status_code == 401
    assert (await client.post(analytics + "/sync")).status_code == 401
    assert (await client.get(analytics + "/metrics", headers=alice)).json() == {
        "total_executions": 3,
        "failed_executions": 1,
        "success_rate": 0.5,
    }
    assert (await client.get(analytics + "/metrics", headers=bob)).json()[
        "total_executions"
    ] == 0
    assert (await client.get(analytics + "/executions", headers=bob)).json() == []
    assert (await client.delete(path, headers=alice)).status_code == 204
    with SessionLocal() as db:
        assert db.query(Execution).count() == 0


async def test_input_validation_and_destination_restrictions(client):
    headers = await login(client)
    for query in ("?limit=0", "?limit=101", "?skip=-1"):
        assert (await client.get(workflows + query, headers=headers)).status_code == 422
    for data in ({**workflow, "name": " "}, {**workflow, "config": {"payload": []}}):
        assert (
            await client.post(workflows, headers=headers, json=data)
        ).status_code == 422
    for config in ({}, {"target": "https://example.test/not-configured"}):
        data = {"name": "Draft", "config": config}
        record = (await client.post(workflows, headers=headers, json=data)).json()
        path = workflows + str(record["id"]) + "/execute"
        assert (await client.post(path, headers=headers)).status_code == 422
    assert (await client.get(analytics + "/executions", headers=headers)).json() == []


@pytest.mark.parametrize("code", [202, 302, 500, None])
async def test_dispatch_and_metrics(client, monkeypatch, code):
    calls = []

    @contextmanager
    def send(method, url, **kwargs):
        assert method == "POST" and kwargs["follow_redirects"] is False
        calls.append((url, kwargs["json"]))
        if code is None:
            raise httpx.ReadTimeout("timed out")
        yield httpx.Response(code)

    monkeypatch.setattr(httpx, "stream", send)
    headers = await login(client)
    record = (await client.post(workflows, headers=headers, json=workflow)).json()
    path = workflows + str(record["id"]) + "/execute"
    result = await client.post(path, headers=headers)
    assert result.status_code == (200 if code == 202 else 502)
    history = (await client.get(analytics + "/executions", headers=headers)).json()
    assert len(history) == 1 and history[0]["completed_at"]
    assert history[0]["status"] == ("success" if code == 202 else "failed")
    assert history[0]["logs"] == {"http_status": code}
    metrics = (await client.get(analytics + "/metrics", headers=headers)).json()
    assert metrics["success_rate"] == (1 if code == 202 else 0)
    sync = await client.post(analytics + "/sync", headers=headers)
    assert sync.status_code == (202 if code == 202 else 502)
    assert calls == [
        ("https://example.test/alerts", {"priority": "high"}),
        ("https://example.test/sync", {"source": "postgres", "destination": "sheets"}),
    ]


async def test_webhook_authentication_and_repeat_deliveries(client, monkeypatch):
    url = "/webhooks/incoming/alerts"
    body = json.dumps({"message": "hello"}).encode()
    key = settings.WEBHOOK_SECRET.get_secret_value().encode()
    digest = hmac.digest(key, b"alerts." + body, "sha256").hex()
    headers = {"X-Signature": "sha256=" + digest, "Content-Type": "application/json"}
    assert (await client.post(url, json={})).status_code == 401
    assert (await client.post(url, content=b"{}", headers=headers)).status_code == 401
    first, second = [
        (await client.post(url, content=body, headers=headers)).json() for _ in range(2)
    ]
    assert first["id"] != second["id"]
    path = f"/webhooks/status/{first['id']}"
    assert (
        await client.get(path, headers={"X-Receipt": second["receipt"]})
    ).status_code == 401
    result = await client.get(path, headers={"X-Receipt": first["receipt"]})
    assert result.json()["status"] == "received"
    with SessionLocal() as db:
        assert db.query(Webhook).count() == 2
    monkeypatch.setattr(settings, "WEBHOOK_SECRET", None)
    assert (await client.post(url, content=body, headers=headers)).status_code == 503


def test_upgrade_existing_unique_index(database):
    initialize_database()
    with database.begin() as conn:
        conn.exec_driver_sql("DROP INDEX ix_webhooks_endpoint")
        conn.exec_driver_sql(
            "CREATE UNIQUE INDEX ix_webhooks_endpoint ON webhooks (endpoint)"
        )
        conn.exec_driver_sql("INSERT INTO webhooks (endpoint) VALUES ('source')")
    initialize_database()
    initialize_database()
    assert not any(i["unique"] for i in inspect(database).get_indexes("webhooks"))
    with SessionLocal.begin() as db:
        db.add(Webhook(endpoint="source"))
        db.flush()
        assert db.query(Webhook).count() == 2


def test_database_password_round_trip():
    config = Settings(DATABASE_URL=None, POSTGRES_PASSWORD="p@ss:/?#%word")
    assert config.database_url.password == "p@ss:/?#%word"
