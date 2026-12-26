import sqlite3

db = sqlite3.connect("jobs.db")
row = db.execute("""
    SELECT COUNT(*),
           SUM(company = ''),
           SUM(content_html = ''),
           SUM(last_seen > first_seen)
    FROM raw_jobs
""").fetchone()

print("Total | No company | No content | Seen again:", row)
db.close()