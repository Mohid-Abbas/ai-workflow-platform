# ⚡ AI Workflow Automation Platform

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.168+-009688.svg)](https://fastapi.tiangolo.com)
[![n8n](https://img.shields.io/badge/n8n-Workflow%20Automation-FF6D5A.svg)](https://n8n.io)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15+-336791.svg)](https://postgresql.org)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED.svg)](https://docker.com)

FastAPI stores workflows and delivery history in PostgreSQL and sends JSON to configured n8n webhooks. Each account has its own workflows, destinations, execution log and metrics. The four example n8n workflows need service credentials and destination settings before use.

## 🏗️ System Architecture

```mermaid
graph LR
    Client[API client] -->|Bearer token| API[FastAPI]
    Sender[Webhook sender] -->|Signed POST| API
    API --> DB[(PostgreSQL)]
    API -->|Configured POST| Engine[n8n]
    Engine --> Services[Slack, Sheets and other services]
```

Incoming webhook requests are logged separately. They do not automatically start a workflow. Redis is included in Compose for development and currently unused by the API.

## 📁 Project Structure

```
ai-workflow-platform/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── auth.py          # JWT authentication
│   │   │   ├── webhooks.py      # Webhook receivers
│   │   │   ├── workflows.py     # Workflow CRUD
│   │   │   └── analytics.py     # Metrics endpoints
│   │   ├── core/
│   │   │   ├── config.py        # Environment settings
│   │   │   └── database.py      # PostgreSQL connection
│   │   └── services/
│   │       ├── sync_service.py  # n8n webhook delivery
│   │       └── monitor_service.py # Execution tracking
│   └── requirements.txt
├── n8n_workflows/
│   ├── gmail_to_slack.json      # Email notification flow
│   ├── notion_to_sheets.json    # Data backup flow
│   ├── error_handling_template.json # Bounded retries and email alert
│   └── webhook_trigger.json     # HTTP endpoint flow
├── docker-compose.yml
├── init-db.sql                  # Initial PostgreSQL users table
└── README.md
```

## 🛠️ Setup & Installation

### Docker Compose

Run these commands from the repository root.

1. Copy `.env.example` to `.env`. Generate separate random values for `SECRET_KEY` and `POSTGRES_PASSWORD`. For example, run the following command once per value.

   ```bash
   python -c "import secrets; print(secrets.token_hex(32))"
   ```

   Set a third independent value for `WEBHOOK_SECRET` to enable signed incoming requests. Signing keys must be at least 32 characters. Keep secrets out of Git.

2. Start the services and create an API account. The command prompts for a password of at least 12 characters.

   ```bash
   docker compose up -d --build
   docker compose exec backend python -m app.create_user alice@example.com
   ```

3. Open [API docs](http://localhost:8000/docs), select **Authorize**, and enter your email in the username field and your password. Check [database health](http://localhost:8000/health). The legacy `/dashboard` link redirects to the API docs.

4. Set up the owner account in the [n8n editor](http://localhost:5678). This account is separate from the API login. Import a JSON template from `n8n_workflows/`, configure its credentials and resources, and publish it to use its production trigger.

Compose publishes ports on loopback only. PostgreSQL uses port 5432 and Redis uses 6379. For browser clients on other origins, set `CORS_ORIGINS` to a JSON array of trusted origins.

### Upgrading an existing installation

- Back up your database. Keep the existing PostgreSQL credentials until you rotate them in PostgreSQL itself. Editing `.env` alone does not update a persistent database.
- Replace the previous example secret. The fixed demo login and `dummy_token` no longer work. To keep ownership of workflows under the old seeded account, use `docker compose exec backend python -m app.create_user admin@example.com --reset`. Use the same flag to reset other existing passwords. A password reset invalidates that account's tokens.
- API startup replaces the old unique `ix_webhooks_endpoint` index with a non-unique index, preserving previous deliveries. Update senders to use signatures as described below.

### Local Python development

Use Python 3.11 in an activated virtual environment. Set `SECRET_KEY` in the root `.env` file. For a local SQLite database, set `DATABASE_URL=sqlite:///./local.sqlite3`. For PostgreSQL, configure the `POSTGRES_*` values and create the database first. The account needs permission to create tables and indexes.

```bash
cd backend
python -m pip install -r requirements-dev.txt
python -m app.create_user alice@example.com
python -m uvicorn app.main:app --reload
```

Run `python -m pytest -q` from the repository root or the backend directory. Tests use temporary SQLite databases and simulated n8n responses.

## 🔌 Running a workflow

Set `N8N_WEBHOOKS` in the root `.env` file to map a lower-case login email and a destination name to a production n8n webhook. Use `localhost` in place of `n8n` when running the API outside Compose. Replace the example paths with your own.

```dotenv
N8N_WEBHOOKS='{"alice@example.com":{"alerts":"http://n8n:5678/webhook/incoming_webhook","sync":"http://n8n:5678/webhook/sync"}}'
```

Recreate the backend with `docker compose up -d backend` or restart the local API after configuration changes. Only grant access to destinations that can safely accept JSON supplied by that account. Keep n8n credentials in n8n.

1. Sign in using the API docs or send a form with `username` and `password` to `POST /api/v1/auth/token`. Pass the returned access token as `Authorization: Bearer <token>`. The default lifetime is 30 minutes.
2. Send this body to `POST /api/v1/workflows/`.

   ```json
   {
     "name": "Priority alert",
     "config": {
       "target": "alerts",
       "payload": {"priority": "high"}
     }
   }
   ```

3. Call `POST /api/v1/workflows/{id}/execute` with the returned ID. A draft can have an empty configuration. Execution requires a configured target. The API returns 422 for missing targets and 502 for unsuccessful delivery.

A successful execution means n8n returned HTTP 2xx. If n8n responds immediately, downstream steps may still fail. Check the n8n execution log for their outcome. A timeout can occur after the receiver accepts the request, so check before retrying.

| Endpoint | Behavior |
| --- | --- |
| `GET /api/v1/workflows/` | List your workflows with `skip` and `limit` (1–100) |
| `GET /api/v1/workflows/{id}` | Read one workflow |
| `PUT /api/v1/workflows/{id}` | Replace the name and configuration |
| `DELETE /api/v1/workflows/{id}` | Delete the workflow and its execution history |
| `GET /api/v1/analytics/executions` | Latest 50 executions, newest first |
| `GET /api/v1/analytics/metrics` | Total executions, failures and success fraction among completed runs |
| `POST /api/v1/analytics/sync` | Send `source` and `destination` query values to the configured `sync` webhook. Defaults are `postgres` and `sheets`. Supply your own sync workflow. |

### Receiving signed webhooks

Use a public source label for `{token}` in `POST /webhooks/incoming/{token}`. The sender and API share `WEBHOOK_SECRET`. The example uses the exact bytes sent and signs the source label too.

```python
import hmac
import os

import httpx

source = "alerts"
body = b'{"priority":"high"}'
key = os.environ["WEBHOOK_SECRET"].encode()
digest = hmac.digest(key, source.encode() + b"." + body, "sha256").hex()
response = httpx.post(
    f"http://localhost:8000/webhooks/incoming/{source}",
    content=body,
    headers={"Content-Type": "application/json", "X-Signature": "sha256=" + digest},
)
response.raise_for_status()
delivery = response.json()
status = httpx.get(
    f"http://localhost:8000/webhooks/status/{delivery['id']}",
    headers={"X-Receipt": delivery["receipt"]},
)
print(status.json())
```

Each accepted delivery gets its own ID and receipt, including retries. The receipt confirms storage. Protect it like a credential. Rotating the webhook secret invalidates existing receipts.

## n8n templates

- **Gmail to Slack** polls for messages and posts the subject. Set up Gmail, Slack, the channel and any desired filters.
- **Notion to Sheets** watches page updates. Choose the Notion database and configure the destination spreadsheet and column mapping.
- **Webhook Logic** routes POST requests by lowercase `priority`. Configure the Slack channel for `high` and the spreadsheet for `low`.
- **Error Handling Template** makes up to three HTTP attempts, five seconds apart, and routes errors to email. Set the request URL, SMTP credentials, sender and recipient.

## 📸 Screenshots and design examples

![n8n Workflow Canvas](./docs/n8n-canvas.png)

The [dashboard](./docs/api-dashboard.svg) and [webhook log](./docs/webhook-logs.svg) illustrations are design examples. The running API exposes JSON and interactive documentation.

## 🔮 Future Enhancements

- [ ] **AI-Powered Workflow Suggestions**: GPT-4 integration to recommend automations based on usage patterns
- [ ] **Multi-tenancy**: Organization-based isolation for SaaS offering
- [ ] **Visual Workflow Builder**: React-based drag-and-drop interface
- [ ] **Custom Nodes**: Python SDK for third-party integrations
- [ ] **Workflow Versioning**: Git-like version control for workflows

## 📄 License

MIT License - feel free to use for educational and commercial purposes.

## 👤 Author

**Muhammad Mohid Abbas**
- BSAI Undergraduate @ FAST-NUCES
- AI Automation & Agentic Systems

[LinkedIn](https://www.linkedin.com/in/muhammad-mohid-abbas/) | [GitHub](https://github.com/Mohid-Abbas) | [Email](mailto:mohidabbas.ai@gmail.com)
