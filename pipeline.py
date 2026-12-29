import logging
import os
import sqlite3
import subprocess
import sys
from pathlib import Path

import psycopg
from dotenv import load_dotenv

os.chdir(Path(__file__).parent)
Path("logs").mkdir(exist_ok=True)
logging.basicConfig(
    format="%(asctime)s %(levelname)s %(message)s", level=logging.INFO,
    handlers=[logging.FileHandler("logs/pipeline.log"), logging.StreamHandler()])

for script in ("ingest.py", "skills.py", "load.py"):
    result = subprocess.run([sys.executable, script],
                            capture_output=True, text=True)
    if result.returncode != 0:
        logging.error("%s failed:\n%s", script, result.stderr)
        sys.exit(1)
    logging.info("%s OK\n%s", script, result.stdout.strip())

# Quality checks
load_dotenv()
src = sqlite3.connect("jobs.db")
raw = src.execute("SELECT COUNT(*) FROM raw_jobs").fetchone()[0]
src.close()

with psycopg.connect(os.environ["DATABASE_URL"]) as pg:
    loaded, missing = pg.execute("""
        SELECT COUNT(*),
               COUNT(*) FILTER (WHERE job_type IS NULL OR location IS NULL)
        FROM fact_job""").fetchone()

if loaded != raw:
    logging.error("Row mismatch: raw=%s loaded=%s", raw, loaded)
    sys.exit(1)
if missing:
    logging.warning("%s jobs have no job type or location", missing)
logging.info("Pipeline succeeded: %s jobs", loaded)