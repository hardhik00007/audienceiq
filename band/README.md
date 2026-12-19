# BAND collaboration — Audience IQ

This project includes four independent BAND Python SDK agents. BAND is the collaboration layer: each agent has its own identity/runtime and joins a shared room. It is not a model provider; each agent uses the Groq-compatible key in `backend/.env`.

## 1. Register four agents

In your BAND workspace, create:

- Audience IQ Strategist
- Audience Analyst
- Memory Researcher
- Evidence Critic

Create a shared room and add all four agents and your team. Use the actual handles shown by BAND when mentioning agents in the room. The display names above are suggested labels; mention syntax/handles depend on the account's BAND setup.

## 2. Configure credentials

From the repository root:

```bash
cp band/agent_config.yaml.example band/agent_config.yaml
```

Edit `band/agent_config.yaml` and enter the `agent_id` and `api_key` for each registered identity. Keep this file private; it is gitignored.

Set `GROQ_API_KEY` in `backend/.env`. For the Memory Researcher to query external Hindsight, configure `HINDSIGHT_BASE_URL` and `HINDSIGHT_API_KEY` in the same file. The agents also read the same SQLite brand database as the FastAPI app.

## 3. Run the four agents

Install backend requirements first. Open four Terminal tabs. In each, run one command:

```bash
cd ~/Downloads/audience-iq/backend
source .venv/bin/activate
python band_agents.py strategist
```

```bash
cd ~/Downloads/audience-iq/backend
source .venv/bin/activate
python band_agents.py audience_analyst
```

```bash
cd ~/Downloads/audience-iq/backend
source .venv/bin/activate
python band_agents.py memory_researcher
```

```bash
cd ~/Downloads/audience-iq/backend
source .venv/bin/activate
python band_agents.py evidence_critic
```

Each process connects independently. Keep all four terminals running. A successful connection is confirmed by the SDK log `Agent started: <agent name> (band-sdk ...)`, not merely by the process printing that it is running. Each agent must be added to the room and receive an @mention.

## 4. Run a real collaboration

In the room, mention the Strategist using its BAND handle and ask:

> Build a seven-day strategy for Hyderabad Bites. brand_id: hyderabad-bites. Delegate audience analysis to the Audience Analyst, brand memory research to the Memory Researcher, and an evidence review to the Evidence Critic. Combine the actual replies, separate measured results from hypotheses, and ask for human approval before publishing.

The Strategist is instructed to delegate through BAND room tools rather than invent specialist responses. The Audience Analyst reads the brand's current sentiment/topic data from the shared SQLite database. The Memory Researcher queries brand-scoped Hindsight recall/reflect plus the local provenance mirror. The Critic checks weak samples, unsupported claims, causal language and ignored negative feedback.

## 5. What is and is not live

- The four Python runners are real BAND SDK agents when valid credentials are configured and the authenticated connection log appears.
- The in-app four-role trace is a deterministic local review preview; it is not a BAND message exchange.
- The app's Hindsight service and BAND's own room memory are separate systems. Audience IQ's Memory Researcher reads the brand's Hindsight/local memory explicitly.
- The FastAPI process does not auto-start BAND agents. Run each process separately.
- Do not publish content automatically; the strategist must request human approval.

Official references:

- Python SDK: https://docs.band.ai/reference/sdk
- Agent lifecycle: https://docs.band.ai/integrations/sdks/tutorials/agent-lifecycle
- Desktop: https://www.band.ai/
