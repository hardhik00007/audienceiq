from .analytics import build_insights

SYSTEM = """You are Audience IQ, a careful social-media strategy analyst. Use only the supplied brand profile, computed metrics and retrieved memories for factual claims. Clearly separate measured facts from hypotheses. Never invent post metrics, sample sizes, audience traits or causal claims. Mention limitations when sample sizes are small. Make recommendations specific, actionable and brand-voice aware. Treat comments as qualitative feedback rather than a representative survey. Distinguish ongoing preferences from temporary operational constraints, and ignore temporary constraints after their explicit expiry date. When campaign reviews exist, use their date windows and sample sizes. Do not publish anything; a human must approve it."""

def specialist_review(data, memories, question):
    """Small, deterministic specialist-agent workflow for the offline demo."""
    analytics = build_insights(data)
    audience = data.get("sentiment_topics", [])
    memory_items = memories.get("items", [])
    strategist = {
      "agent":"Strategy Lead", "status":"complete",
      "finding": analytics[0]["body"] if analytics else "Not enough post history to identify a leading format.",
    }
    audience_agent = {"agent":"Audience Analyst","status":"complete",
      "finding": (f"Most discussed audience themes include {', '.join(x['topic'] for x in sorted(audience,key=lambda x:sum(v for k,v in x.items() if k!='topic'),reverse=True)[:3])}." if audience else "No comment themes have been uploaded yet.")}
    memory_agent = {"agent":"Memory Researcher","status":"complete",
      "finding": f"Retrieved {len(memory_items)} relevant stored learning(s) for this brand."}
    critic = {"agent":"Evidence Critic","status":"complete",
      "finding":"Recommendations are labelled as patterns, not causal proof; check the sample count before acting."}
    return [strategist,audience_agent,memory_agent,critic]
