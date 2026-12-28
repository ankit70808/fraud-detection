USE CatchTheFraudDB;
GO

-- Query 1: transactions, frauds, fraud rate and fraud amount
-- first row = all 284,807 rows, second row = after removing the duplicate rows

SELECT
    'All rows' AS data_version,
    COUNT(*) AS total_transactions,
    SUM(CASE WHEN Class = 1 THEN 1 ELSE 0 END) AS fraud_count,
    CAST(100.0 * SUM(CASE WHEN Class = 1 THEN 1 ELSE 0 END) / COUNT(*) AS DECIMAL(10, 4)) AS fraud_rate_percent,
    CAST(10000.0 * SUM(CASE WHEN Class = 1 THEN 1 ELSE 0 END) / COUNT(*) AS DECIMAL(10, 2)) AS frauds_per_10000,
    SUM(CASE WHEN Class = 1 THEN Amount ELSE 0 END) AS fraud_amount
FROM dbo.cc

UNION ALL

SELECT
    'Without duplicates',
    COUNT(*),
    SUM(CASE WHEN Class = 1 THEN 1 ELSE 0 END),
    CAST(100.0 * SUM(CASE WHEN Class = 1 THEN 1 ELSE 0 END) / COUNT(*) AS DECIMAL(10, 4)),
    CAST(10000.0 * SUM(CASE WHEN Class = 1 THEN 1 ELSE 0 END) / COUNT(*) AS DECIMAL(10, 2)),
    SUM(CASE WHEN Class = 1 THEN Amount ELSE 0 END)
FROM dbo.cc
WHERE is_duplicate = 0;