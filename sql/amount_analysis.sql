USE CatchTheFraudDB;
GO

-- Query 3: amount bands (0-10, 10-50, 50-200, 200-1000, above 1000)

WITH banded AS (
    SELECT
        Amount,
        Class,
        CASE
            WHEN Amount < 10 THEN '0-10'
            WHEN Amount < 50 THEN '10-50'
            WHEN Amount < 200 THEN '50-200'
            WHEN Amount < 1000 THEN '200-1000'
            ELSE '1000+'
        END AS amount_band,
        CASE
            WHEN Amount < 10 THEN 1
            WHEN Amount < 50 THEN 2
            WHEN Amount < 200 THEN 3
            WHEN Amount < 1000 THEN 4
            ELSE 5
        END AS band_order
    FROM dbo.cc
)

SELECT
    amount_band,
    COUNT(*) AS transactions,
    SUM(CASE WHEN Class = 1 THEN 1 ELSE 0 END) AS fraud_count,
    CAST(100.0 * SUM(CASE WHEN Class = 1 THEN 1 ELSE 0 END) / COUNT(*) AS DECIMAL(10, 4)) AS fraud_rate_percent,
    CAST(AVG(Amount) AS DECIMAL(18, 2)) AS average_amount
FROM banded
GROUP BY amount_band, band_order
ORDER BY band_order;