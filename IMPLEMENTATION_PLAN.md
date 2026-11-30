# WooCRM AI Implementation Plan

## Delivery sequence

1. Establish a modular monorepo, configuration, database schema, and developer documentation.
2. Implement a FastAPI backend with SQLite persistence, password hashing, signed bearer tokens, validation, and a demo-data bootstrap.
3. Add CRM APIs for customers, profiles, orders, dashboard metrics, activities, segmentation, and workflow review.
4. Add WooCommerce REST client configuration and paginated customer/order synchronization with duplicate-safe upserts and explicit sync status.
5. Add an AI assistant service that uses a configurable OpenAI-compatible chat endpoint and a clearly identified deterministic fallback.
6. Build the React/Vite/Tailwind application with login, dashboard, customer list/profile, orders, assistant, automation, integration, and settings views.
7. Add backend tests for auth, CRUD/search, segmentation, validation, demo/sync behavior, and AI fallback; document frontend verification steps.
8. Run available tests and production builds, correct any failures, and document integration constraints.

## Acceptance criteria

- The app starts locally with SQLite and seeded demo data using documented commands.
- Protected APIs require a valid signed token; passwords are hashed.
- Customer and order data are persisted and linked; manual edits and deletion work.
- WooCommerce credentials remain on the server, and sync reports honest success/error state.
- AI responses say when they come from rule-based fallback; email drafts require review before any send action.
- Dashboard and customer segments are calculated from real persisted data.
- The interface has responsive navigation, loading/error/empty states, and working page actions.
- Automated tests exercise core backend behavior and pass locally.
