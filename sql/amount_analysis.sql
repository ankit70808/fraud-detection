USE CatchTheFraudDB;


WITH AmountGroups AS (

    SELECT

        Amount,

        Class,

        CASE

            WHEN Amount >= 0 AND Amount < 10
                THEN '0-10'

            WHEN Amount >= 10 AND Amount < 50
                THEN '10-50'

            WHEN Amount >= 50 AND Amount < 200
                THEN '50-200'

            WHEN Amount >= 200 AND Amount <= 1000
                THEN '200-1000'

            ELSE 'Above 1000'

        END AS Amount_Band

    FROM dbo.cc

)


SELECT

    Amount_Band,

    COUNT(*) AS Total_Transactions,

    SUM(
        CASE
            WHEN Class = 1 THEN 1
            ELSE 0
        END
    ) AS Fraud_Count,

    CAST(

        100.0 * SUM(
            CASE WHEN Class = 1 THEN 1 ELSE 0 END
        ) / COUNT(*)

        AS DECIMAL(10, 4)

    ) AS Fraud_Rate,

    AVG(Amount) AS Average_Amount

FROM AmountGroups

GROUP BY Amount_Band

ORDER BY

    CASE Amount_Band

        WHEN '0-10' THEN 1
        WHEN '10-50' THEN 2
        WHEN '50-200' THEN 3
        WHEN '200-1000' THEN 4
        WHEN 'Above 1000' THEN 5

    END;
