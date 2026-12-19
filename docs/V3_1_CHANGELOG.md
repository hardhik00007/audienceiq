# Audience IQ 3.1 — Memory trust release

Fixed
- Strategist answers are no longer stored as semantic memory (fixes the recursive "What the brand memory adds" nesting). Chats live only in `conversations`.
- Legacy `conversation_experience` rows are hidden from recall and the Brand Memory view (kept in the DB, not deleted).
- Memory retention is idempotent locally: the same brand+kind+fact updates the existing row. Running "Learning pass" repeatedly no longer inflates the count.
- Strategist memory section is concise, clipped, cites memory IDs, and appears once.
- Customer Voice examples are de-duplicated; each theme reports `distinct_comments`.
- Re-uploading an identical CSV returns 409 (hash check). Add `&force=true` to override.

Not changed / not verified
- Hindsight Cloud, Groq, BAND and Meta are not verified live. External Hindsight dedupe is untested.
- Full Brand Data Studio (preview/mapping/dataset catalog) is still planned.
- Seed data still contains 7 identical copies of each demo comment (kept for compatibility).
