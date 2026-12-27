CREATE TABLE IF NOT EXISTS dim_company (
    company_id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS dim_skill (
    skill_id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS fact_job (
    job_id TEXT PRIMARY KEY,
    company_id INT NOT NULL REFERENCES dim_company,
    title TEXT NOT NULL,
    location TEXT,
    job_type TEXT,
    published_date DATE
);
CREATE TABLE IF NOT EXISTS bridge_job_skill (
    job_id TEXT REFERENCES fact_job,
    skill_id INT REFERENCES dim_skill,
    PRIMARY KEY (job_id, skill_id)
);