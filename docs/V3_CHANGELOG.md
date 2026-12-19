# Audience IQ 3.0 changelog

## Preserved from 2.0

- Existing Next.js editorial UI and responsive layout.
- Three seeded brands and existing SQLite records.
- Analytics, forecasts, drift and competitor benchmarking.
- Posts/comments/competitor CSV imports.
- Hindsight adapter with local fallback and brand-scoped memory banks.
- Groq strategist, chat history, weekly planner and BAND specialist runner setup.

## Added in 3.0

- Customer Voice workspace with theme aggregation, sentiment breakdowns, representative comment excerpts and potential demand/friction signals.
- Raw comment CSV import (`comment` required; `created_at` and `post_id` optional) with Groq classification when configured and a disclosed keyword heuristic fallback otherwise.
- Campaign records with goals and date windows.
- Campaign autopsy comparing the campaign period to the immediately preceding equal-length baseline period where data exists.
- Campaign reviews persisted in SQLite and retained as `campaign_outcome` Hindsight memories with evidence and limitations.
- Typed human feedback with category and ongoing/temporary duration, persisted separately and retained using distinct memory kinds.
- Customer voice, recent campaign reviews and human feedback included in strategist context.
- Weekly planner adapts two content slots to customer demand/friction when available.
- New backend tests for raw comments, customer voice, typed constraints and campaign autopsy.

## Compatibility notes

Database changes are additive `CREATE TABLE IF NOT EXISTS` statements. Existing 2.0 SQLite databases are not dropped or reseeded. Existing endpoints and CSV formats remain available. If you have a previous database, back it up before upgrading as good practice.

## Known limitations

- Local database remains SQLite; use a deliberate migration before production PostgreSQL deployment.
- Instagram/Meta OAuth and API sync are documented as the next connector milestone but are not implemented or claimed as live in 3.0.
- Raw-comment labels are provisional and should be reviewed.
- Campaign before/after comparison is descriptive, not causal.
- Full Next.js build could not be verified in this packaging environment because `npm install` timed out; run it locally and report any build output.
