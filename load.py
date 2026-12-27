import html
import os
import re
import sqlite3
from email.utils import parsedate_to_datetime
from pathlib import Path

import psycopg
from dotenv import load_dotenv


def field(content, label):
    match = re.search(rf"<strong>{label}:</strong>\s*(.*?)<br", content)
    return html.unescape(match.group(1)).strip() if match else None


load_dotenv()
src = sqlite3.connect("jobs.db")

with psycopg.connect(os.environ["DATABASE_URL"]) as pg:
    pg.execute(Path("schema.sql").read_text())
    pg.execute("""TRUNCATE bridge_job_skill, fact_job, dim_company, dim_skill
                  RESTART IDENTITY""")

    jobs = src.execute("""SELECT job_id, title, company, content_html, published
                          FROM raw_jobs""").fetchall()
    for job_id, title, company, content, published in jobs:
        company_id = pg.execute("""
            INSERT INTO dim_company (name) VALUES (%s)
            ON CONFLICT (name) DO UPDATE SET name = excluded.name
            RETURNING company_id""", (company,)).fetchone()[0]
        date = parsedate_to_datetime(published).date() if published else None
        pg.execute("INSERT INTO fact_job VALUES (%s, %s, %s, %s, %s, %s)",
                   (job_id, company_id, title, field(content, "Location"),
                    field(content, "Job Type"), date))

    for job_id, skill in src.execute("SELECT job_id, skill FROM job_skills"):
        skill_id = pg.execute("""
            INSERT INTO dim_skill (name) VALUES (%s)
            ON CONFLICT (name) DO UPDATE SET name = excluded.name
            RETURNING skill_id""", (skill,)).fetchone()[0]
        pg.execute("INSERT INTO bridge_job_skill VALUES (%s, %s)",
                   (job_id, skill_id))

    for table in ("fact_job", "dim_company", "dim_skill", "bridge_job_skill"):
        count = pg.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        print(f"{table:18} {count}")

src.close()