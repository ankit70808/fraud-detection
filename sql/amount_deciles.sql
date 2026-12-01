USE CatchTheFraudDB;


WITH AmountDeciles AS (

    SELECT

        Amount,

        Class,

        NTILE(10) OVER (

            ORDER BY Amount

        ) AS Amount_Decile

    FROM dbo.cc

)


SELECT

    Amount_Decile,

    COUNT(*) AS Total_Transactions,

    SUM(
        CASE
            WHEN Class = 1 THEN 1
            ELSE 0
        END
    ) AS Fraud_Count,

    AVG(Amount) AS Average_Amount,

    CAST(

        100.0 * SUM(
            CASE WHEN Class = 1 THEN 1 ELSE 0 END
        ) / COUNT(*)

        AS DECIMAL(10, 4)

    ) AS Fraud_Rate

FROM AmountDeciles

GROUP BY Amount_Decile

ORDER BY Amount_Decile;
