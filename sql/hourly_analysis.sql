USE CatchTheFraudDB;
GO

-- Query 2: fraud count and fraud rate for every hour (0 to 47) and 3 hour moving average

WITH hourly AS (
    SELECT
        CAST(FLOOR([Time] / 3600) AS INT) AS hour_idx,
        COUNT(*) AS total_transactions,
        SUM(CASE WHEN Class = 1 THEN 1 ELSE 0 END) AS fraud_count
    FROM dbo.cc
    GROUP BY CAST(FLOOR([Time] / 3600) AS INT)
)

SELECT
    hour_idx,
    total_transactions,
    fraud_count,
    CAST(100.0 * fraud_count / total_transactions AS DECIMAL(10, 4)) AS fraud_rate_percent,
    AVG(CAST(fraud_count AS FLOAT)) OVER (
        ORDER BY hour_idx
        ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
    ) AS moving_avg_3_hours
FROM hourly
ORDER BY hour_idx;