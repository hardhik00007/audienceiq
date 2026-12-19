# Architecture — Audience IQ 2.0

```text
Next.js editorial workspace
  ├─ Overview / Analytics / Planner
  ├─ AI Strategist chat
  ├─ Memory Center
  └─ CSV imports + human feedback
        │ REST / JSON
        ▼
FastAPI service
  ├─ Deterministic analytics engine
  │    ├─ Engagement by format / topic / time
  │    ├─ Historical uncertainty ranges
  │    ├─ 30-day content-mix drift
  │    └─ User-supplied competitor benchmark
  ├─ Evidence-grounded offline strategist / optional Groq
  ├─ Hindsight client: retain / recall / reflect
  ├─ Local SQLite memory mirror and fallback
  └─ Separate BAND SDK agent runners
       ├─ Strategist
       ├─ Audience Analyst
       ├─ Memory Researcher
       └─ Evidence Critic
        │
        ▼
SQLite
  ├─ brands
  ├─ posts
  ├─ audience_comments
  ├─ competitor_posts
  ├─ memories
  └─ conversations
```

## Memory lifecycle

1. **Retain:** performance observations, imports, human feedback and strategist conversations are stored under a stable brand-specific Hindsight bank ID. SQLite mirrors the retained items for local inspection and offline testing.
2. **Recall:** each new chat query retrieves brand-scoped memory. Hindsight recall text is included in the model prompt alongside the local provenance mirror.
3. **Reflect:** when Hindsight is configured and reachable, the strategist requests a reflection over accumulated knowledge. Local fallback lists the relevant retained observations and clearly reports local mode.
4. **Update:** new post data, campaign outcomes or user corrections become new experiences/observations. Old records remain inspectable; the app does not silently rewrite history.

## Analytics definitions and guardrails

- Engagement rate = (likes + comments + shares + saves) / impressions × 100.
- Format forecasts are historical means with approximate mean ± 1.96 standard errors. They are not machine-learned predictions and are not guarantees.
- Drift compares topic/format proportions in the latest 30-day window with the preceding 30-day window. It describes the mix of published content; it cannot prove individual audience preferences changed.
- Competitor benchmarks are only as reliable as the CSV supplied by the user. Cross-platform rates may not be comparable.
- Sample-size labels are heuristics for transparency, not statistical significance tests.

## BAND collaboration

Each BAND runner is a separate process and identity. The strategist uses room tools to delegate to peers. The Memory Researcher reads the shared brand-scoped Hindsight/local memory; the Audience Analyst reads the matching brand's comment analytics. The in-app specialist trace is explicitly a local preview and is not represented as a live BAND exchange.

## Data isolation and production hardening

Every API call includes a `brand_id`; SQL queries filter by that ID and Hindsight bank IDs are derived from it. A production deployment should additionally add authentication, tenant authorization, rate limits, audit logging, data retention controls, secrets management, and formal evaluation before any content publishing capability is introduced.
