# Testing

Run backend API tests from the `backend/` directory with `pytest -q`. The suite checks unauthenticated access and login, customer create/search/update/delete, duplicate and input validation, seeded dashboard/segments/orders, assistant fallback labeling, and workflow generation/editing.

The suite uses the local SQLite test database `backend/test_woocrm.db`. Remove that file to reset test data.

Build the frontend with `cd frontend; npm install; npm run build`. This catches JSX and bundler errors.

## Manual browser check

1. Start the API and frontend using README commands and log in with demo credentials.
2. Confirm dashboard cards, chart, segments, activities, customers, and orders load.
3. Add, search, edit, open, and delete a customer; verify profile order history.
4. Ask the assistant for a customer summary and verify fallback labeling with no LLM key.
5. Generate workflow suggestions, edit one, and approve it; confirm UI says no email was sent.
6. Open WooCommerce integration. Without credentials, sync should produce a clear configuration error. Live API synchronization requires a real staging store and was not tested here.

Frontend browser E2E automation is not included yet.
