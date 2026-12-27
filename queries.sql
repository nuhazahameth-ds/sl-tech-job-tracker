-- Skill demand by job type
SELECT f.job_type, s.name AS skill, COUNT(*) AS jobs
FROM fact_job f
JOIN bridge_job_skill b ON b.job_id = f.job_id
JOIN dim_skill s ON s.skill_id = b.skill_id
GROUP BY f.job_type, s.name
ORDER BY f.job_type, jobs DESC;