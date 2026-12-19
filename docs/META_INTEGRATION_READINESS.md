# Official social platform integration — readiness notes

Audience IQ 3.0 intentionally starts with CSV imports. The project does **not** claim to have a live Instagram connection, OAuth flow, webhook receiver or publishing capability.

## Instagram Graph API path

Before implementation:
1. Register a Meta developer app and configure the relevant Instagram API product.
2. Confirm the pilot business uses an eligible Instagram Professional account (Business or Creator) and satisfies the current account/Page linking requirements for the chosen login flow.
3. Request only the permissions required for the exact read use cases (media metadata, insights and comments). Standard vs Advanced Access and App Review requirements can affect which accounts the app can serve.
4. Implement OAuth authorization-code handling and secure token storage on the backend. Never expose access tokens to the browser or commit them to Git.
5. Fetch only media and insights belonging to the authorized account; paginate results and handle expired/revoked tokens, rate limits and permission errors.
6. Normalize platform metrics into the existing `posts` model while preserving the source metric names and collection timestamp. Avoid comparing unlike metrics across platforms.
7. Add webhook support only after app configuration and permission requirements are satisfied. Validate webhook signatures and deduplicate events.
8. Keep publishing and customer replies out of scope until a separate permission, review and human-approval workflow is implemented.

## Official references

- Meta Insights API overview: https://developers.facebook.com/docs/insights/overview
- Meta Insights guides: https://developers.facebook.com/docs/insights/guides/
- Instagram API collection and permissions: https://www.postman.com/meta/instagram/documentation/6yqw8pt/instagram-api
- Instagram webhooks: https://developers.facebook.com/docs/graph-api/webhooks/getting-started/webhooks-for-instagram/

The exact permissions, endpoints and metric availability change over time and vary by API login flow and media type. Re-check current Meta documentation before implementing the connector.

## Connector design in Audience IQ

Keep a provider adapter boundary rather than adding Graph API calls directly to route handlers:

- `connectors/base.py`: normalized provider interface and typed records.
- `connectors/instagram.py`: OAuth, token refresh, media, insights and comment retrieval.
- `connectors/normalization.py`: map source metrics to canonical fields while preserving raw metric names.
- `sync_runs`: record account, cursor, start/end time, counts, status and errors.
- `external_accounts`: store provider account identifiers and encrypted tokens (use a proper secret manager in production).

The CSV import remains available as a fallback and for reproducible judging demos.
