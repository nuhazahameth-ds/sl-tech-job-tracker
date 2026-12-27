import re
import sqlite3
from html.parser import HTMLParser

SKILLS = {
    "Python": r"python", "SQL": r"sql", "Java": r"java",
    "JavaScript": r"javascript", "PostgreSQL": r"postgres(?:ql)?",
    "Power BI": r"power\s?bi", "Azure": r"azure", "AWS": r"aws",
    "Spark": r"(?:apache\s+|py)spark", "Airflow": r"airflow",
    "Docker": r"docker", "Machine Learning": r"machine\s+learning",
}

class TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_data(self, data):
        self.parts.append(data)

def clean(html):
    parser = TextExtractor()
    parser.feed(html)
    parser.close()
    return " ".join(" ".join(parser.parts).split())

def find_skills(text):
    return [name for name, pattern in SKILLS.items()
            if re.search(rf"(?<!\w)(?:{pattern})(?!\w)", text, re.I)]

db = sqlite3.connect("jobs.db")
db.execute("""CREATE TABLE IF NOT EXISTS job_skills (
    job_id TEXT, skill TEXT, PRIMARY KEY (job_id, skill))""")
db.execute("DELETE FROM job_skills")  # rebuild from raw each run

for job_id, title, html in db.execute(
        "SELECT job_id, title, content_html FROM raw_jobs").fetchall():
    for skill in find_skills(title + " " + clean(html)):
        db.execute("INSERT INTO job_skills VALUES (?, ?)", (job_id, skill))
db.commit()

for skill, jobs in db.execute("""SELECT skill, COUNT(*) FROM job_skills
                                 GROUP BY skill ORDER BY COUNT(*) DESC"""):
    print(f"{skill:18} {jobs}")
db.close()
