USE CatchTheFraudDB;


;WITH Hours AS (

    SELECT 0 AS hour_idx

    UNION ALL

    SELECT hour_idx + 1
    FROM Hours
    WHERE hour_idx < 47

),


Hourly AS (

    SELECT

        FLOOR([Time] / 3600.0) AS hour_idx,

        COUNT(*) AS total_transactions,

        SUM(
            CASE
                WHEN Class = 1 THEN 1
                ELSE 0
            END
        ) AS fraud_count

    FROM dbo.cc

    GROUP BY FLOOR([Time] / 3600.0)

),


CompleteHours AS (

    SELECT

        h.hour_idx,

        ISNULL(a.total_transactions, 0) AS total_transactions,

        ISNULL(a.fraud_count, 0) AS fraud_count

    FROM Hours h

    LEFT JOIN Hourly a
        ON h.hour_idx = a.hour_idx

)


SELECT

    hour_idx,

    total_transactions,

    fraud_count,

    CASE
        WHEN total_transactions = 0 THEN 0

        ELSE
            100.0 * fraud_count /
            total_transactions
    END AS fraud_rate,

    AVG(
        CAST(fraud_count AS FLOAT)
    ) OVER (

        ORDER BY hour_idx

        ROWS BETWEEN 2 PRECEDING
        AND CURRENT ROW

    ) AS moving_average_3_hours

FROM CompleteHours

ORDER BY hour_idx

OPTION (MAXRECURSION 100);
