deployed website link :- https://audience-iq-web-production.up.railway.app/
# Audience IQ 3.0

**Brand intelligence that remembers.** A local-first social media strategy workspace built with Next.js, FastAPI, SQLite, Groq-compatible chat completions, Hindsight persistent memory, and optional BAND agent collaboration.

## What changed in 3.0

Audience IQ 3.0 preserves all 2.0 workflows and adds a restaurant-first business workflow:

- **Customer Voice workspace:** groups comments by topic, sentiment and sample count; surfaces potential demand and friction with representative examples.
- **Raw comments import:** upload a CSV with a `comment` column; Groq can classify sentiment/topic, with a transparent keyword heuristic fallback when no LLM key is configured. Labels are provisional and should be reviewed.
- **Campaign records and autopsy:** define a campaign date window and goal, compare campaign-period post metrics with the immediately preceding equal-length period, inspect customer themes and retain a campaign outcome in brand-scoped memory. The comparison is descriptive, not causal.
- **Typed human feedback:** distinguish customer/owner preferences, operational constraints and campaign lessons; ongoing preferences and temporary constraints are stored as different memory kinds.
- **Memory-aware planning and chat:** customer-voice opportunities, recent campaign reviews and human feedback are included in the strategist/planner context.
- **Additive SQLite migrations:** new campaign and feedback tables are created without deleting existing 2.0 brands, posts, comments, conversations or memories.

## What changed in 2.0

- Editorial visual redesign: warm paper, ink, terracotta and olive; Fraunces display typography; responsive workspace navigation; no generic blue-gradient SaaS theme.
- Evidence-aware analytics: per-format and per-topic sample sizes, confidence labels, and historical engagement ranges with uncertainty bounds.
- Preference drift detector: compares the latest 30-day content mix with the previous 30-day window and flags meaningful topic/format share shifts. It is descriptive, not a claim that individual audience members changed preferences.
- Competitor benchmarking: import a CSV of competitor posts you are permitted to analyse and compare their engagement rate with the brand baseline.
- Safer CSV ingestion: 5 MB limit, UTF-8 checks, date validation, non-negative metric validation and clear row-level errors.
- Hindsight recall results and reflection are included in the strategist's prompt, while SQLite keeps a local provenance mirror.
- BAND specialist runners can read the same brand-scoped local analytics and Hindsight memory when a brand ID/name is included in the room request.
- Three synthetic sample brands remain available so the project works before connecting external services.

## Stack

- Frontend: Next.js 15, React 19, TypeScript, Recharts, Lucide
- Backend: FastAPI, Python, SQLite
- LLM: Groq-compatible OpenAI chat-completions endpoint (optional)
- Memory: Hindsight Python client (optional external service; local SQLite fallback)
- Agent collaboration: BAND Python SDK (optional, four independently registered agents)

## Requirements

- macOS, Windows or Linux
- Python 3.11+
- Node.js 20.9+ (Node 22 recommended)
- npm

Check versions:

```bash
python3 --version
node --version
npm --version
```

## Run on macOS

Unzip the archive. The extracted project folder is `audience-iq`.

### Terminal 1 — backend

```bash
cd ~/Downloads/audience-iq/backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8000
```

Backend health: http://localhost:8000/api/health  
Interactive API docs: http://localhost:8000/docs

### Terminal 2 — frontend

```bash
cd ~/Downloads/audience-iq/frontend
npm install
npm run dev
```

Open http://localhost:3000. Keep both terminals running. Stop either process with `Control + C`.

## First five-minute test

1. Open the app and select **Hyderabad Bites**.
2. Review the Overview and Analytics pages. The initial dataset is synthetic and labelled as such.
3. Click **Run learning pass**. This stores measured patterns with evidence notes and sample-size-weighted confidence.
4. Open **Memory Center** and inspect the retained observations and source labels.
5. Open **AI Strategist** and ask: `What should we publish next week, and what evidence supports that?`
6. Add a correction or campaign outcome with **Teach the brand** and ask the same question again.
7. Open **Analytics** to inspect drift, historical ranges and competitor benchmarking.
8. Switch brands and confirm the memory and metrics are isolated.

## Configure Groq (optional)

Edit `backend/.env`:

```dotenv
GROQ_API_KEY=your_key_here
GROQ_MODEL=openai/gpt-oss-120b
GROQ_BASE_URL=https://api.groq.com/openai/v1
```

Restart FastAPI after changing `.env`. Without a key, the app uses its evidence-grounded offline strategist. Metrics are always computed in Python, not invented by the LLM.

## Configure Hindsight (optional, recommended for the hackathon demo)

The project uses the official `hindsight-client` Python SDK. Set the endpoint and key supplied by your Hindsight deployment in `backend/.env`:

```dotenv
HINDSIGHT_BASE_URL=http://localhost:8888
HINDSIGHT_API_KEY=
```

For Hindsight Cloud, use the Cloud API base URL and API key shown in your Hindsight account rather than the local example above. Restart FastAPI. Check `/api/health`; the app reports `hindsight` only after a successful version check. The local SQLite fallback is not Hindsight and is labelled separately.

The app creates a stable memory bank per brand, retains campaign observations and human feedback, recalls relevant memories, and includes Hindsight recall + reflect results in the Groq prompt. The local database mirrors retained records for inspectability and offline testing.

Official docs: https://hindsight.ai/oss/sdks/python  
Hindsight project: https://github.com/HindsightAI/hindsight

## CSV imports

Use the templates in `backend/data/`.

### Posts

Required columns: `posted_at,format,topic,impressions,likes,comments,shares,saves`  
Optional columns: `id,platform,caption`

`posted_at` must be ISO-8601, for example `2026-12-01T19:00:00`. Metrics must be non-negative integers.

### Audience comments

Required columns: `comment,sentiment,topic`  
Sentiment must be `positive`, `neutral` or `negative`.

### Competitor benchmark

Required columns: `competitor,posted_at,format,topic,impressions,engagements`

Competitor data is user-provided and is not independently verified. Only upload data you have permission to analyse. Competitor engagement rate is calculated as `engagements / impressions × 100`; it is not directly comparable across platforms unless the metric definitions and collection methods match.

All CSV uploads are limited to 5 MB.

## Campaign intelligence — new in 3.0

1. Import post metrics covering the campaign period and, if possible, the immediately preceding equal-length baseline period.
2. Open Campaign intelligence and create a campaign record with its goal and date window.
3. Run Campaign autopsy.
4. Review campaign-period post count, average engagement rate, baseline comparison, customer themes and limitations.
5. The review is retained as a `campaign_outcome` memory for the brand.

A before/after comparison is observational. Do not claim that the campaign caused an engagement change unless a suitable controlled design supports that conclusion. If posts are sparse or dates do not overlap the imported dataset, the review will show that the evidence is insufficient.

## Customer voice — new in 3.0

The Customer voice workspace groups imported comments by topic and sentiment, shows a small set of example comments, and surfaces possible demand/friction opportunities. A high count is a reason to investigate, not proof that all customers share the same view. The workspace also shows typed human feedback.

## BAND collaboration — four real SDK agents

BAND Desktop is part of the hackathon workflow. Download and sign in to BAND Desktop, then register four agents in the BAND platform:

- Audience IQ Strategist
- Audience Analyst
- Memory Researcher
- Evidence Critic

Create a shared room and add all four agents and the team. Copy `band/agent_config.yaml.example` to `band/agent_config.yaml`, then add each registered agent's ID and API key. The real credentials file is gitignored.

Set `GROQ_API_KEY` in `backend/.env`. Install backend requirements, then run each role in its own terminal from the `backend` directory:

```bash
source .venv/bin/activate
python band_agents.py strategist
python band_agents.py audience_analyst
python band_agents.py memory_researcher
python band_agents.py evidence_critic
```

Run each command in a separate terminal tab. Confirm the SDK's `Agent started: ...` log after authentication; a process saying it started before authentication is not sufficient proof of connection. All four agents must be room participants and receive messages via the correct BAND @mentions/handles.

In the room, ask the strategist to create a plan and include `brand_id: hyderabad-bites` (or the exact brand name). The Memory Researcher queries that brand's Hindsight/local memory, and the Audience Analyst reads that brand's comment analytics. The Strategist delegates, reviews their actual replies, and asks the Evidence Critic to challenge weak claims. Human approval is required before publishing.

Official SDK reference: https://docs.band.ai/reference/sdk  
Agent lifecycle: https://docs.band.ai/integrations/sdks/tutorials/agent-lifecycle  
BAND Desktop: https://www.band.ai/

**Important:** the in-app specialist trace is a local preview. Only a verified message exchange in the actual BAND room demonstrates live BAND collaboration. The four SDK agents are not automatically started by the FastAPI process; start them separately as above.

## Important interpretation notes

- Seeded post metrics and comments are synthetic demo data, not live Instagram/TikTok/LinkedIn data.
- CSV imports are real data supplied by the user; check source and metric definitions.
- Engagement-rate ranges are historical mean ± approximate 1.96 standard errors. They are descriptive uncertainty ranges, not a trained predictive model or guaranteed outcome.
- Preference drift compares content mix between time windows. It does not identify individual-level preference changes.
- Competitor benchmarks are only meaningful when platforms, definitions and data collection are comparable.
- The application does not publish posts or access social accounts. Publishing requires official platform APIs, permission and human approval.

## Two-person team split

**Builder A — backend / intelligence:** Hindsight, Groq, analytics, CSV validation, data isolation, BAND agent setup and API tests.  
**Builder B — frontend / product / demo:** visual QA, dashboard, chat/planner UX, memory timeline, responsive checks and demo recording.

## Project checks

From the `backend` directory run `python -m pytest -q tests` (pytest is included in `requirements.txt`). The suite covers the original 2.0 workflows plus raw-comment import, customer voice aggregation, typed temporary constraints, campaign autopsy and date validation. The Next.js production build requires `npm install` first.

## Real-world pilot

See `docs/PILOT_PLAYBOOK.md` for a small restaurant pilot, baseline collection, owner feedback, evaluation metrics and demo protocol. See `docs/META_INTEGRATION_READINESS.md` before starting an Instagram Graph API integration.

## 3.1
See docs/V3_1_CHANGELOG.md. Duplicate CSV imports now return 409 (use `force=true` to override).
