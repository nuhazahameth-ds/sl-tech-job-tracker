import sqlite3

db = sqlite3.connect("jobs.db")
for (url,) in db.execute("SELECT job_id FROM job_skills WHERE skill = ?", ("Java",)):
    print(url)
    print([s for (s,) in db.execute(
        "SELECT skill FROM job_skills WHERE job_id = ?", (url,))])
db.close()