CREATE OR ALTER VIEW vw_department_monthly_cost AS
SELECT
    d.department_id,
    d.name AS department_name,
    FORMAT(u.event_time, 'yyyy-MM') AS usage_month,
    SUM(u.cost_amount) AS total_cost
FROM usage_events u
JOIN departments d ON d.department_id = u.department_id
GROUP BY d.department_id, d.name, FORMAT(u.event_time, 'yyyy-MM');
GO

-- R1: Cost per department per month
SELECT department_name, usage_month, total_cost
FROM vw_department_monthly_cost
ORDER BY usage_month DESC, total_cost DESC;

-- R2: Most used prompt templates
SELECT
    p.prompt_id,
    p.title,
    COUNT(u.event_id) AS usage_count,
    COALESCE(SUM(u.tokens_used), 0) AS total_tokens
FROM prompt_templates p
LEFT JOIN usage_events u ON u.prompt_id = p.prompt_id
GROUP BY p.prompt_id, p.title
ORDER BY usage_count DESC, total_tokens DESC;

-- R3: Violations by type
SELECT
    violation_type,
    COUNT(*) AS total_violations,
    SUM(CASE WHEN status = 'Open' THEN 1 ELSE 0 END) AS open_count
FROM violations
GROUP BY violation_type
ORDER BY total_violations DESC;
