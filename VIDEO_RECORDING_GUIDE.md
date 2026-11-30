# Hack-AI-thon Video Recording Guide

Record two separate videos so the planning work and the implementation are easy to assess. A clear screen recording with voice-over is enough; a webcam is optional. Aim for about 2 minutes per video.

## Before recording

1. Start the backend in one terminal:

   ```powershell
   cd "C:\Users\prath\OneDrive\Desktop\kilowott hackathon\backend"
   python -m uvicorn app.main:app --host 127.0.0.1 --port 8001
   ```

2. Start the frontend in a second terminal:

   ```powershell
   cd "C:\Users\prath\OneDrive\Desktop\kilowott hackathon\frontend"
   npm run dev
   ```

3. Open `http://127.0.0.1:5173` and confirm the demo login works. Keep terminals and the browser zoom large enough to read. Do not show `.env` values, API keys, browser local storage, or real customer details. The visible demo account is `admin@woocrm.ai`; the demo password is `DemoPass123!`.

## Video 1 — Phase 1: Planning

**Suggested length:** 1:45–2:15. Show the project brief, then `IMPLEMENTATION_PLAN.md` and `ARCHITECTURE.md`.

### Narration script

> Hi, this is my Phase 1 planning overview for WooCRM AI, an AI-assisted CRM for WooCommerce businesses.
>
> The problem I’m addressing is that customer contact details, order history, and follow-up decisions are often spread across separate tools. The goal is to bring those records together so a business can understand customer value, spot inactivity, and prepare relevant communication.
>
> I scoped the project around a working local application: a React dashboard, a FastAPI backend, and SQLite storage. The core features are customer and order management, business metrics, customer segmentation, a WooCommerce sync path, and an assistant that can prepare summaries and email drafts. Communication drafts require human review; the system does not send email automatically.
>
> For integration, the backend is designed to call the WooCommerce REST API for customers and orders. It paginates results and matches records using WooCommerce IDs and customer email to avoid duplicate imports. Credentials belong in backend environment configuration and should never be exposed to the browser.
>
> The AI integration is configurable through environment variables for an OpenAI-compatible chat endpoint. If there is no API key or the provider fails, the app returns rule-based guidance and labels it as fallback instead of claiming it came from a language model.
>
> My assumptions are that the store can provide REST API credentials, that the demo can run locally without a live store or paid AI service, and that users approve any communication before sending it. I also set transparent segmentation rules: high-value customers are based on spending, inactive customers on days since activity, regular customers on repeat orders, and remaining customers are new.
>
> The plan is to implement the backend and database first, connect the frontend to real API routes, then verify authentication, customer CRUD, segmentation, fallback behavior, and duplicate-safe sync. The deliverables include setup, architecture, API, and testing documentation. That is the scope and foundation I used for Phase 2.

### Screen cues

- 0:00–0:15: Show the project title and a brief description of the customer problem.
- 0:15–0:45: Show `IMPLEMENTATION_PLAN.md` and its delivery sequence/acceptance criteria.
- 0:45–1:15: Show the architecture diagram in `ARCHITECTURE.md`.
- 1:15–1:50: Point to the integration, AI fallback, segmentation, and human-review assumptions.
- 1:50–2:05: Close with what Phase 2 will implement and verify.

## Video 2 — Phase 2: Execution

**Suggested length:** 2:30–3:30. Show the running app, then selected code/doc files and test/build results. Do not try to read every source file on screen.

### Narration script

> This is Phase 2: execution of WooCRM AI. I implemented the project as a React and Vite frontend connected to a modular FastAPI backend, with SQLAlchemy models stored in SQLite.
>
> I’ll start in the browser. The demo workspace uses a local login. The overview page displays customer, order, revenue, and repeat-customer totals, along with sales history, customer segments, and recent activity. The customer page supports searching and segment filtering, and lets me add, edit, delete, and open customer profiles. A profile includes purchase totals and recorded order history.
>
> The orders page shows order status and totals. The AI assistant uses stored customer and order context when a customer is selected. In this demo, no LLM key is configured, so the response is explicitly labeled rule-based fallback. With a provider configured server-side, the same endpoint can use the configured chat completion API.
>
> The automation page creates welcome, inactive-customer, and pending-order email drafts. I can edit and approve a draft, but approval only records the review decision; no email is sent. This keeps the user in control.
>
> In the backend, route groups separate authentication, CRM, assistant/workflows, and integration. Shared services calculate customer segments, build dashboard data, prepare assistant responses, and synchronize WooCommerce. Sync reads credentials from the backend environment, fetches customers and orders with pagination, matches records to prevent duplicates, and stores last-sync time and counts. Live store credentials were not available for a live integration test, so I verified sync behavior with mocked API responses.
>
> I verified the backend with six passing tests covering authentication, customer CRUD and search, validation, dashboard and segmentation, fallback responses, workflow behavior, and duplicate-safe sync. The Vite production build also succeeds. The full setup, environment variables, API routes, architecture, and test steps are documented in the README and supporting project guides.
>
> That concludes the implementation walkthrough. The local demo runs with sample data, and WooCommerce and language-model credentials can be added later through backend environment configuration.

### Screen cues

- 0:00–0:15: Show the running dashboard at `http://127.0.0.1:5173`.
- 0:15–0:55: Navigate Overview → Customers → a customer profile → Orders.
- 0:55–1:25: Use the AI Assistant with a customer selected; point out the fallback label.
- 1:25–1:50: Generate workflow suggestions; edit or approve one and point out that it was not sent.
- 1:50–2:20: Show the integration status page, then briefly show `backend/app/services/woo.py` without opening a secret file.
- 2:20–2:50: Show `backend/tests/test_api.py` and a terminal with `6 passed`; optionally show the successful `npm run build` output.
- 2:50–3:10: Show the README startup instructions and close.

## Recording tips

- Speak at a steady pace and use the screen cues as prompts; it is fine to paraphrase the scripts.
- Record each phase as a separate file and give them clear names, such as `WooCRM_Phase1_Planning.mp4` and `WooCRM_Phase2_Execution.mp4`.
- Before the execution recording, refresh the app so it starts on the dashboard. If an API request fails, restart the backend and frontend and confirm the dashboard loads before recording.
- The backend command intentionally omits `--reload` because reload caused a Windows permission issue in this environment.
- The frontend has a Vite chunk-size warning in its production build; the build still completes successfully.
