from datetime import datetime
from .db import db
from .config import HINDSIGHT_BASE_URL, HINDSIGHT_API_KEY

class MemoryService:
    """Hindsight-first memory adapter with a durable SQLite fallback for offline demos."""
    def __init__(self):
        self.client = None
        self.mode = "local"
        if HINDSIGHT_BASE_URL:
            try:
                from hindsight_client import Hindsight
                kwargs = {"base_url": HINDSIGHT_BASE_URL}
                if HINDSIGHT_API_KEY:
                    kwargs["api_key"] = HINDSIGHT_API_KEY
                self.client = Hindsight(**kwargs)
                self.mode = "hindsight"
            except Exception:
                self.client = None
                self.mode = "local-fallback"

    def check_connection(self):
        if not self.client:
            return self.mode
        try:
            self.client.get_version()
            self.mode = "hindsight"
        except Exception:
            self.mode = "local-fallback"
        return self.mode

    def bank_id(self, brand_id: str) -> str:
        # Keep brand memories isolated by a stable, sanitized bank identifier.
        return "audience_iq_" + "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in brand_id)

    def retain(self, brand_id: str, content: str, kind: str = "learning", evidence: str = "", confidence: float = .7, expires_at: str = None):
        external = False
        if self.client:
            try:
                bank = self.bank_id(brand_id)
                try:
                    self.client.create_bank(
                        bank_id=bank,
                        name=f"Audience IQ · {brand_id}",
                        mission="Remember brand-specific audience preferences, measured post performance, campaign outcomes, feedback and changing patterns. Distinguish evidence from hypotheses; preserve uncertainty and contradictions.",
                    )
                except Exception:
                    pass  # Bank already exists; continue with retain.
                enriched = f"[{kind}] {content}\nEvidence: {evidence}\nConfidence: {confidence:.2f}" + (f"\nExpiry: {expires_at}. Treat this as temporary and ignore after this date." if expires_at else "")
                self.client.retain(bank_id=bank, content=enriched)
                external = True
            except Exception:
                self.mode = "local-fallback"
        src = "hindsight" if external else "local"
        with db() as c:
            # Idempotent: identical brand+kind+fact updates the existing row instead of inserting a duplicate.
            norm = " ".join(content.lower().split())
            existing = next((r for r in c.execute("SELECT id,content FROM memories WHERE brand_id=? AND kind=?", (brand_id, kind)).fetchall()
                             if " ".join(r["content"].lower().split()) == norm), None)
            if existing:
                c.execute("UPDATE memories SET evidence=?,confidence=?,source=?,expires_at=?,created_at=CURRENT_TIMESTAMP WHERE id=?",
                          (evidence, confidence, src, expires_at, existing["id"]))
            else:
                c.execute("INSERT INTO memories(brand_id,kind,content,evidence,confidence,source,expires_at) VALUES(?,?,?,?,?,?,?)",
                          (brand_id, kind, content, evidence, confidence, src, expires_at))
        return external

    def recall(self, brand_id: str, query: str, limit: int = 8):
        external_text = ""
        if self.client:
            try:
                result = self.client.recall(bank_id=self.bank_id(brand_id), query=query)
                external_text = "\n".join(getattr(item, "text", str(item)) for item in getattr(result, "results", []))
            except Exception:
                self.mode = "local-fallback"
        terms = [t.lower().strip(".,?!") for t in query.split() if len(t) > 3]
        with db() as c:
            rows = c.execute("SELECT * FROM memories WHERE brand_id=? AND kind != 'conversation_experience' AND (expires_at IS NULL OR date(expires_at) >= date('now')) ORDER BY id DESC LIMIT 80", (brand_id,)).fetchall()
        scored = []
        for row in rows:
            hay = (row["content"] + " " + row["evidence"] + " " + row["kind"]).lower()
            score = sum(1 for term in terms if term in hay)
            scored.append((score, row))
        scored.sort(key=lambda x: (x[0], x[1]["id"]), reverse=True)
        selected = [dict(r) for score, r in scored[:limit] if score > 0]
        if not selected:
            selected = [dict(r) for r in rows[:min(limit, len(rows))]]
        return {"items": selected, "hindsight_result": external_text, "mode": self.mode}

    def reflect(self, brand_id: str, query: str):
        if self.client:
            try:
                answer = self.client.reflect(bank_id=self.bank_id(brand_id), query=query)
                return getattr(answer, "text", str(answer))
            except Exception:
                self.mode = "local-fallback"
        recalled = self.recall(brand_id, query, 12)["items"]
        return "\n".join(f"- {x['content']} (confidence {x['confidence']:.0%}; evidence: {x['evidence']})" for x in recalled) or "No accumulated memory yet."

memory = MemoryService()
