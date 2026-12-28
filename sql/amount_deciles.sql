USE CatchTheFraudDB;
GO

-- Query 4: 10 equal groups (deciles) of Amount and the fraud rate in each
-- many transactions have the same Amount, so NTILE can split them into two neighbour deciles

WITH deciles AS (
    SELECT
        Amount,
        Class,
        NTILE(10) OVER (ORDER BY Amount) AS decile
    FROM dbo.cc
)

SELECT
    decile,
    COUNT(*) AS transactions,
    MIN(Amount) AS min_amount,
    MAX(Amount) AS max_amount,
    SUM(CASE WHEN Class = 1 THEN 1 ELSE 0 END) AS fraud_count,
    CAST(100.0 * SUM(CASE WHEN Class = 1 THEN 1 ELSE 0 END) / COUNT(*) AS DECIMAL(10, 4)) AS fraud_rate_percent
FROM deciles
GROUP BY decile
ORDER BY decile;