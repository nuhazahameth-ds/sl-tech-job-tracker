import sqlite3
from datetime import datetime, timezone

import feedparser

URL = "https://itpro.lk/rss/ai-and-data/"

feed = feedparser.parse(URL)
if feed.get("status") != 200 or not feed.entries:
    raise SystemExit(f"Feed failed: status={feed.get('status')}")

db = sqlite3.connect("jobs.db")
db.execute("""
    CREATE TABLE IF NOT EXISTS raw_jobs (
        job_id TEXT PRIMARY KEY,
        title TEXT,
        company TEXT,
        content_html TEXT,
        published TEXT,
        first_seen TEXT,
        last_seen TEXT
    )
""")

now = datetime.now(timezone.utc).isoformat()
before = db.execute("SELECT COUNT(*) FROM raw_jobs").fetchone()[0]

for job in feed.entries:
    content = job.content[0].value if "content" in job else ""
    db.execute("""
        INSERT INTO raw_jobs VALUES (?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(job_id) DO UPDATE SET
            title = excluded.title,
            content_html = excluded.content_html,
            last_seen = excluded.last_seen
    """, (job.id, job.title, job.get("author", ""), content,
          job.get("published", ""), now, now))

db.commit()
after = db.execute("SELECT COUNT(*) FROM raw_jobs").fetchone()[0]
print(f"Fetched: {len(feed.entries)} | New: {after - before} | Total: {after}")
db.close()