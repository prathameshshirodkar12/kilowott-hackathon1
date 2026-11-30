# WooCRM AI

WooCRM AI is a local-first customer intelligence workspace for WooCommerce teams. It combines CRM records, purchase history, transparent customer segments, dashboard analytics, reviewable communication workflows, and an AI assistant with an honest rule-based fallback.

## Problem statement

Commerce teams often have customer and order data scattered across store tools, making it hard to see who is returning, who may need a follow-up, or what communication is timely. WooCRM AI puts those records and suggested next actions in one place.

## Features

- Bearer-token authentication with Argon2 password hashing.
- Dashboard metrics, revenue chart, customer segment counts, activity feed, and recent customers.
- Customer CRUD, search, segment filters, profile, purchase totals, and order history.
- Orders list with status and revenue summary.
- WooCommerce REST API customer and order sync with pagination, upsert matching, and sync error reporting.
- Demo mode seeded with sample customers and orders.
- LLM assistant via configurable OpenAI-compatible chat completions API; deterministic rule-based responses are labeled as fallback.
- Workflow suggestions for welcomes, pending orders, and inactive customers. Drafts can be edited and approved; approval does not send email.
- Activity logging for customer, sync, AI, and workflow actions.
- Responsive React dashboard styled with Tailwind CSS, charts via Recharts, and Lucide icons.

## Architecture and stack

See [ARCHITECTURE.md](ARCHITECTURE.md) for module boundaries, schema, trust boundaries, and segment rules. Backend uses Python, FastAPI, SQLAlchemy, and SQLite. Frontend uses React, Vite, Tailwind, Recharts, and Lucide React.

## Database structure

- `users`: email and password hash.
- `customers`: contact details, registration time, optional WooCommerce customer ID.
- `orders`: status, total, currency, date, optional WooCommerce order ID, foreign key to customer.
- `activities`: chronological user-visible audit events.
- `workflows`: editable communication drafts with review status.

SQLite tables are created at API startup. Demo records are inserted on first start when `DEMO_MODE=true` and the customer table is empty.

## Installation

Requirements: Python 3.10+ and Node.js 18+.

1. Copy `.env.example` to `backend/.env`.
2. From `backend/`, create a virtual environment and start the API:

   ```powershell
   cd backend
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   python -m uvicorn app.main:app --host 127.0.0.1 --port 8001
   ```

   The API is at `http://127.0.0.1:8001`; interactive API docs are at `http://127.0.0.1:8001/docs`.

3. In another terminal, start the frontend:

   ```powershell
   cd frontend
   npm install
   npm run dev
   ```

   Open `http://localhost:5173`.

## Demo mode

`DEMO_MODE=true` enables local demo account and sample data. Sign in with `admin@woocrm.ai` and `DemoPass123!` (change these before sharing a demo). Demo mode does not require a WooCommerce store or LLM API key. The dashboard and core CRM pages work using the SQLite sample dataset.

## Environment variables

Copy `.env.example` to `backend/.env`; settings are read by the backend only.

| Variable | Purpose |
| --- | --- |
| `DATABASE_URL` | SQLAlchemy URL; defaults to local SQLite |
| `SECRET_KEY` | JWT signing key; set a random value outside a local demo |
| `ACCESS_TOKEN_MINUTES` | Token lifetime |
| `CORS_ORIGINS` | Comma-separated trusted browser origins |
| `DEMO_MODE`, `DEMO_EMAIL`, `DEMO_PASSWORD` | Demo bootstrap and login |
| `WOO_URL`, `WOO_CONSUMER_KEY`, `WOO_CONSUMER_SECRET` | Server-side WooCommerce REST credentials |
| `LLM_API_KEY`, `LLM_BASE_URL`, `LLM_MODEL` | Optional OpenAI-compatible chat endpoint |
| `HIGH_VALUE_THRESHOLD`, `INACTIVE_DAYS` | Segment thresholds |

Never put API secrets in frontend environment variables. The integration screen explains server `.env` setup; it does not persist credentials submitted through the browser.

## WooCommerce integration

Create REST API credentials in WooCommerce and set them in `backend/.env`. The API calls `/wp-json/wc/v3/customers` and `/orders` with basic auth over HTTPS, requesting 100 records per page until a partial page is returned. Customer upserts match WooCommerce ID or normalized email; orders match WooCommerce ID. The integration status endpoint does not currently persist last-sync time. Live-store integration was not exercised in this environment; validate against a staging WooCommerce store before production use.

## AI implementation

When `LLM_API_KEY` is set, the backend posts customer/order context and the requested action to `{LLM_BASE_URL}/chat/completions`. The UI states whether the result came from the LLM or fallback. Without the key, deterministic summaries, email copy, and retention guidance are generated from stored customer data and labeled `Rule-based fallback`. Provider errors also return labeled fallback results. No email-sending service is configured.

## Tests and verification

From `backend/`:

```powershell
pip install -r requirements.txt
pytest -q
```

Frontend production build:

```powershell
cd frontend
npm install
npm run build
```

See [TESTING.md](TESTING.md) for coverage and manual end-to-end checks.

## Limitations and next steps

- This version is single-tenant; user roles and multi-store tenancy are not implemented.
- Per-resource incremental sync is future work; current synchronization is a full paginated pull.
- Email workflows create and approve drafts only; there is no email provider integration or send action.
- Basic bearer tokens are stored in browser local storage. For production, prefer secure HttpOnly cookies, CSRF protection, rate limiting, migrations, secret rotation, and deployment hardening.
- Add frontend E2E automation, background sync jobs, richer product analytics, and configurable segment rules through the UI.
