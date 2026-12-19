import sqlite3
from contextlib import contextmanager
from .config import DATABASE_PATH

@contextmanager
def db():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()

def init_db():
    with db() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS brands (
          id TEXT PRIMARY KEY, name TEXT NOT NULL, category TEXT NOT NULL,
          audience TEXT NOT NULL, voice TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS posts (
          id TEXT PRIMARY KEY, brand_id TEXT NOT NULL REFERENCES brands(id), posted_at TEXT NOT NULL,
          platform TEXT NOT NULL, format TEXT NOT NULL, topic TEXT NOT NULL, caption TEXT DEFAULT '',
          impressions INTEGER NOT NULL DEFAULT 0, likes INTEGER NOT NULL DEFAULT 0,
          comments INTEGER NOT NULL DEFAULT 0, shares INTEGER NOT NULL DEFAULT 0,
          saves INTEGER NOT NULL DEFAULT 0, source TEXT DEFAULT 'synthetic'
        );
        CREATE TABLE IF NOT EXISTS audience_comments (
          id INTEGER PRIMARY KEY AUTOINCREMENT, brand_id TEXT NOT NULL REFERENCES brands(id),
          post_id TEXT, comment TEXT NOT NULL, sentiment TEXT NOT NULL, topic TEXT NOT NULL,
          created_at TEXT DEFAULT CURRENT_TIMESTAMP, source TEXT DEFAULT 'synthetic'
        );
        CREATE TABLE IF NOT EXISTS competitor_posts (
          id INTEGER PRIMARY KEY AUTOINCREMENT, brand_id TEXT NOT NULL REFERENCES brands(id),
          competitor TEXT NOT NULL, posted_at TEXT NOT NULL, format TEXT NOT NULL DEFAULT '',
          topic TEXT NOT NULL DEFAULT '', impressions INTEGER NOT NULL DEFAULT 0,
          engagements INTEGER NOT NULL DEFAULT 0, source TEXT DEFAULT 'imported'
        );
        CREATE TABLE IF NOT EXISTS memories (
          id INTEGER PRIMARY KEY AUTOINCREMENT, brand_id TEXT NOT NULL REFERENCES brands(id),
          kind TEXT NOT NULL, content TEXT NOT NULL, evidence TEXT DEFAULT '', confidence REAL DEFAULT 0.5, expires_at TEXT,
          created_at TEXT DEFAULT CURRENT_TIMESTAMP, source TEXT DEFAULT 'local'
        );
        CREATE TABLE IF NOT EXISTS conversations (
          id INTEGER PRIMARY KEY AUTOINCREMENT, brand_id TEXT NOT NULL REFERENCES brands(id),
          role TEXT NOT NULL, content TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS campaigns (
          id INTEGER PRIMARY KEY AUTOINCREMENT, brand_id TEXT NOT NULL REFERENCES brands(id),
          name TEXT NOT NULL, goal TEXT NOT NULL DEFAULT '', start_date TEXT NOT NULL,
          end_date TEXT NOT NULL, notes TEXT DEFAULT '', status TEXT NOT NULL DEFAULT 'planned',
          created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS campaign_reviews (
          id INTEGER PRIMARY KEY AUTOINCREMENT, campaign_id INTEGER NOT NULL REFERENCES campaigns(id),
          brand_id TEXT NOT NULL REFERENCES brands(id), summary_json TEXT NOT NULL,
          created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS brand_feedback (
          id INTEGER PRIMARY KEY AUTOINCREMENT, brand_id TEXT NOT NULL REFERENCES brands(id),
          category TEXT NOT NULL, duration TEXT NOT NULL DEFAULT 'ongoing',
          content TEXT NOT NULL, outcome TEXT NOT NULL DEFAULT 'human_feedback',
          expires_at TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS imports (
          id INTEGER PRIMARY KEY AUTOINCREMENT, brand_id TEXT NOT NULL REFERENCES brands(id),
          kind TEXT NOT NULL, filename TEXT DEFAULT '', sha256 TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE INDEX IF NOT EXISTS idx_imports_hash ON imports(brand_id, kind, sha256);
        CREATE INDEX IF NOT EXISTS idx_posts_brand_date ON posts(brand_id, posted_at);
        CREATE INDEX IF NOT EXISTS idx_memories_brand ON memories(brand_id, created_at);
        CREATE INDEX IF NOT EXISTS idx_comments_brand ON audience_comments(brand_id);
        CREATE INDEX IF NOT EXISTS idx_competitors_brand ON competitor_posts(brand_id, competitor);
        CREATE INDEX IF NOT EXISTS idx_campaigns_brand_dates ON campaigns(brand_id, start_date, end_date);
        CREATE INDEX IF NOT EXISTS idx_feedback_brand ON brand_feedback(brand_id, created_at);
        """)
        # Additive migration for existing 2.0 databases; never drop prior memory rows.
        memory_columns = {row[1] for row in c.execute("PRAGMA table_info(memories)").fetchall()}
        if "expires_at" not in memory_columns:
            c.execute("ALTER TABLE memories ADD COLUMN expires_at TEXT")
