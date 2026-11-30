# Architecture

WooCRM AI is a local-first, single-tenant CRM with a React SPA and a FastAPI JSON API. The browser stores only a short-lived bearer token; credentials for WooCommerce and the LLM are read by the backend from environment configuration.

## Phase 1 screen cues and architecture

The screen cues below describe the user-facing Phase 1 flow and show which API and data capabilities support each screen. The SPA shares navigation, authentication state, loading/error feedback, and currency formatting across screens.

```mermaid
flowchart LR
  subgraph Browser[React SPA · Vite · Tailwind]
    Login[Login]
    Overview[Workspace overview\nRevenue · customer segments · activity]
    Customers[Customers\nSearch · segment filter · CRUD]
    Profile[Customer profile\nPurchases · order history]
    Orders[Orders\nStatus · revenue]
    Assistant[AI assistant\nInsight · fallback label]
    Automation[Automation\nDraft · edit · approve]
    WooUI[WooCommerce\nConnection status · manual sync]
    Settings[Settings\nWorkspace · AI · segment rules]
  end

  Login -->|POST /auth/login · bearer token| API
  Overview -->|dashboard, customers, activities| API
  Customers -->|customer list, search, CRUD| API
  Profile -->|customer detail and orders| API
  Orders -->|orders| API
  Assistant -->|prompt + optional customer| API
  Automation -->|generate, edit, approve drafts| API
  WooUI -->|status and sync request| API
  Settings -->|workspace and configuration| API

  subgraph Backend[FastAPI]
    API[REST routers\nAuth · CRM · Assistant · Integration]
    Auth[Auth dependency\nJWT validation]
    CRM[CRM services\nMetrics · segmentation · workflows]
    AISvc[Assistant service\nLLM or rule-based fallback]
    Sync[Woo sync service\nPaginated upsert]
    Models[SQLAlchemy models]
  end

  API --> Auth
  API --> CRM
  API --> AISvc
  API --> Sync
  CRM --> Models
  Auth --> Models
  AISvc --> Models
  Sync --> Models
  Models --> DB[(SQLite\nUsers · customers · orders\nactivities · workflows)]
  Sync <-->|Store credentials stay server-side| Woo[WooCommerce REST API]
  AISvc -. optional configured provider .-> LLM[OpenAI-compatible chat API]
```

Workflow approval records a reviewed draft; it does not send email. WooCommerce and LLM credentials remain in backend environment configuration and are never sent to the browser.

## Backend modules

- `app/main.py`: application lifecycle, CORS, schema creation, demo seed.
- `app/core/`: settings, database session, authentication and dependencies.
- `app/models/`: user, customer, order, activity, workflow records.
- `app/schemas/`: validated request and response models.
- `app/routers/`: REST endpoints grouped by resource.
- `app/services/`: business rules, segmentation, WooCommerce sync, AI assistant, workflow creation.

## Data model

`users` stores password hashes. `customers` has a unique email and optional unique WooCommerce ID. `orders` references a customer and has a unique WooCommerce ID when synced. `activities` records chronological audit events. `workflows` stores editable email drafts and review status. Monetary amounts use decimal database columns.

## Trust boundaries

The API validates all input. Argon2 password hashes are used for passwords, signed expiring JWTs for authentication, and WooCommerce/LLM secrets are never sent to the browser. Sync errors are returned without including credentials. No email is sent by the application; workflow drafts require user review.

## Segmentation rules

- High-Value: lifetime spend at or above `HIGH_VALUE_THRESHOLD`.
- Inactive: last order older than `INACTIVE_DAYS`, or no order and registration older than that threshold.
- Regular: at least two orders and not in a higher-priority group.
- New: all remaining customers.

The thresholds are environment configurable and priority order is explicit.
