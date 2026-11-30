# API documentation

Base path: `/api`. JSON API except `204` customer deletion. Interactive schema: `/docs` while the backend is running. All routes except `/health` and `/auth/login` require `Authorization: Bearer <token>`.

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/health` | Liveness |
| POST | `/auth/login` | Exchange email/password for token |
| GET | `/auth/me` | Current account |
| GET | `/dashboard` | KPI, segment, sales, and activity data |
| GET/POST | `/customers` | Search/filter or create customer |
| GET/PUT/DELETE | `/customers/{id}` | Profile, update, delete |
| GET | `/orders` | Order list, optionally `?status=pending` |
| GET | `/activities` | Recent audit events |
| POST | `/assistant` | `customer_id`, `prompt`, and `action` (`insight`, `email`, `retention`) |
| GET | `/workflows` | Draft list |
| POST | `/workflows/generate` | Create eligible review drafts |
| PUT | `/workflows/{id}` | Edit subject/body |
| POST | `/workflows/{id}/approve` | Mark draft approved; does not send |
| GET | `/integration/status` | Configured status, last successful sync time, and record counts without secrets |
| PUT | `/integration/config` | Validates presence only; tells user to configure backend environment |
| POST | `/integration/sync` | Paginated WooCommerce customer/order import |
| GET | `/settings` | Safe configuration summary |

## Examples

Login request: `{"email":"admin@woocrm.ai","password":"DemoPass123!"}`. Successful response includes `access_token` and `token_type`.

Customer create requires `first_name`, `last_name`, and valid `email`; `phone` and `city` are optional. Duplicate email returns `409`; invalid values return `422`; missing records return `404`; unauthenticated requests return `401`.

Assistant response includes `response`, `mode` (`llm` or `rule_based_fallback`), and optional model/notice. Secrets are never returned.
