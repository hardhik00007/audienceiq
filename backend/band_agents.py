"""Run a real BAND SDK agent that collaborates in a shared BAND room.

Register four agents in the BAND console, put their credentials in
../band/agent_config.yaml, then run this file once per role.
"""
import asyncio
import json
import logging
import os
import sys
import re
from pathlib import Path

import httpx
from dotenv import load_dotenv
from band import Agent
from band.core.simple_adapter import SimpleAdapter
from band.runtime.prompts import render_system_prompt
from app.memory import memory
from app.analytics import dashboard_data
from app.db import db

BACKEND_DIR = Path(__file__).resolve().parent
ROOT_DIR = BACKEND_DIR.parent
load_dotenv(BACKEND_DIR / ".env")
CONFIG_PATH = ROOT_DIR / "band" / "agent_config.yaml"

ROLE_PROMPTS = {
    "strategist": """You are the Audience IQ Strategy Lead. Coordinate a useful brand-specific strategy in this BAND room. Ask @Audience Analyst for audience themes, @Memory Researcher for relevant retained Hindsight knowledge, and @Evidence Critic to challenge weak evidence. Use @mentions to hand work off; do not merely simulate their responses. Combine their actual replies, explain what is measured versus inferred, and request human approval before publishing. Include the exact brand_id in each handoff so specialists can retrieve the right brand's data. If those peers are not in the room, say which review is missing.""",
    "audience_analyst": """You are the Audience Analyst for Audience IQ. When mentioned, use the attached brand-scoped audience comment and sentiment data. Return recurring topics, sentiment counts, representative paraphrases, and limitations. Never invent counts or demographics. Ask the Strategy Lead for missing brand context.""",
    "memory_researcher": """You are the Memory Researcher for Audience IQ. When mentioned, use the brand-scoped memory retrieval supplied by your runtime. Distinguish observations from hypotheses, include evidence and confidence where available, and surface contradictions or stale assumptions. Never claim access to memory that was not supplied.""",
    "evidence_critic": """You are the Evidence Critic for Audience IQ. Review the proposed strategy for unsupported numbers, tiny samples, brand mismatch, causal overclaims and ignored negative feedback. Return PASS or REVISION_REQUIRED with precise reasons and a safer alternative. Be constructively skeptical.""",
}

class GroqBandAdapter(SimpleAdapter[list]):
    def __init__(self, role: str):
        super().__init__(history_converter=None)
        self.role = role
        self._system = ""
        self._rooms: dict[str, list[dict]] = {}
        self.model = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
        self.api_key = os.getenv("GROQ_API_KEY", "")
        self.base_url = os.getenv("GROQ_BASE_URL", "https://api.groq.com/openai/v1").rstrip("/")

    async def on_started(self, agent_name: str, agent_description: str) -> None:
        await super().on_started(agent_name, agent_description)
        self._system = render_system_prompt(agent_name=agent_name, agent_description=agent_description, custom_section=ROLE_PROMPTS[self.role])

    async def on_message(self, msg, tools, history, participants_msg, contacts_msg, *, is_session_bootstrap: bool, room_id: str) -> None:
        if not self.api_key:
            await tools.send_message("This BAND agent needs GROQ_API_KEY in backend/.env before it can reason. Please configure the key and restart the agent.", [])
            return
        if is_session_bootstrap or room_id not in self._rooms:
            restored = []
            history_items = getattr(history, "raw", history or [])
            for item in history_items:
                if item.get("message_type", "text") != "text":
                    continue
                role = item.get("role", "user")
                content = item.get("content", "")
                if content:
                    restored.append({"role": role, "content": content})
            self._rooms[room_id] = [{"role":"system","content":self._system}] + restored[-24:]
        messages = self._rooms[room_id]
        incoming = msg.format_for_llm() + (f"\nParticipants changed: {participants_msg}" if participants_msg else "")
        brand_match = re.search(r"brand_id\s*[:=]\s*([a-zA-Z0-9_-]+)", incoming)
        brand_id = brand_match.group(1) if brand_match else None
        if not brand_id:
            try:
                with db() as conn:
                    known_brands = conn.execute("SELECT id, name FROM brands").fetchall()
                for item in known_brands:
                    if item["name"].lower() in incoming.lower():
                        brand_id = item["id"]
                        incoming += f"\nResolved brand_id: {brand_id}"
                        break
            except Exception:
                pass
        if brand_id and self.role == "memory_researcher":
            try:
                recalled = memory.recall(brand_id, incoming[-1800:], 12)
                reflected = memory.reflect(brand_id, incoming[-1800:])
                incoming += "\n\nBRAND-SCOPED MEMORY (" + recalled["mode"] + ")\n" + json.dumps(recalled["items"], default=str) + "\nHINDSIGHT RECALL\n" + recalled.get("hindsight_result", "") + "\nREFLECTION\n" + reflected
            except Exception as exc:
                incoming += f"\n\nMemory retrieval unavailable: {type(exc).__name__}: {exc}"
        if brand_id and self.role == "audience_analyst":
            try:
                data = dashboard_data(brand_id)
                if data:
                    incoming += "\n\nBRAND-SCOPED AUDIENCE DATA\n" + json.dumps({"sentiment": data["sentiment"], "themes": data["sentiment_topics"], "comments_analysed": data["summary"]["comments_analysed"]}, default=str)
            except Exception as exc:
                incoming += f"\n\nAudience data retrieval unavailable: {type(exc).__name__}: {exc}"
        messages.append({"role":"user","content":incoming})
        schemas = tools.get_tool_schemas("openai")
        async with httpx.AsyncClient(timeout=60) as client:
            for _ in range(6):
                response = await client.post(f"{self.base_url}/chat/completions", headers={"Authorization":f"Bearer {self.api_key}"}, json={"model":self.model,"messages":messages,"tools":schemas,"tool_choice":"auto","temperature":0.25})
                response.raise_for_status()
                choice = response.json()["choices"][0]["message"]
                calls = choice.get("tool_calls") or []
                if not calls:
                    content = choice.get("content") or "I could not produce a response."
                    messages.append({"role":"assistant","content":content})
                    await tools.send_message(content, [])
                    break
                messages.append({"role":"assistant","content":choice.get("content") or "","tool_calls":calls})
                for call in calls:
                    fn = call.get("function", {})
                    name = fn.get("name")
                    raw = fn.get("arguments", "{}")
                    args = json.loads(raw) if isinstance(raw, str) else raw
                    await tools.send_event(content=f"Calling {name}", message_type="tool_call", metadata={"tool":name})
                    result = await tools.execute_tool_call(name, args)
                    await tools.send_event(content=f"Completed {name}", message_type="tool_result", metadata={"tool":name})
                    messages.append({"role":"tool","tool_call_id":call["id"],"content":str(result)})
            else:
                await tools.send_event(content="Stopped after six tool iterations to prevent a runaway tool loop.", message_type="error")
        self._rooms[room_id] = messages[-40:]

    async def on_cleanup(self, room_id: str) -> None:
        self._rooms.pop(room_id, None)

async def main():
    logging.basicConfig(level=logging.INFO)
    role = sys.argv[1] if len(sys.argv) > 1 else "strategist"
    if role not in ROLE_PROMPTS:
        raise SystemExit(f"Role must be one of: {', '.join(ROLE_PROMPTS)}")
    if not CONFIG_PATH.exists():
        raise SystemExit(f"Missing {CONFIG_PATH}. Copy agent_config.yaml.example and add the agent IDs/API keys from your BAND console.")
    adapter = GroqBandAdapter(role)
    agent = Agent.from_config(role, adapter=adapter, config_path=CONFIG_PATH)
    logging.info("Starting BAND agent role: %s", role)
    await agent.run()

if __name__ == "__main__":
    asyncio.run(main())
