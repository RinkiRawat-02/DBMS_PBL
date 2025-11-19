-- GROUP BY + Aggregates
SELECT department_id, COUNT(*) AS cnt, AVG(salary) AS avg_sal
FROM employees
GROUP BY department_id
HAVING COUNT(*) > 5
ORDER BY avg_sal DESC;

-- Set Operations
(SELECT name FROM employees WHERE salary > 80000)
UNION ALL
(SELECT name FROM contractors WHERE rate > 100);

-- INSERT
INSERT INTO departments (id, name) VALUES (99, 'AI Lab');

-- Basic SELECT
SELECT * FROM employees WHERE salary > 50000;