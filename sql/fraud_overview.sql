USE CatchTheFraudDB;


SELECT

    COUNT(*) AS Total_Transactions,

    SUM(
        CASE
            WHEN Class = 1 THEN 1
            ELSE 0
        END
    ) AS Fraud_Count,

    SUM(
        CASE
            WHEN Class = 0 THEN 1
            ELSE 0
        END
    ) AS Genuine_Count,

    CAST(
        100.0 * SUM(
            CASE WHEN Class = 1 THEN 1 ELSE 0 END
        ) / COUNT(*)
        AS DECIMAL(10, 4)
    ) AS Fraud_Rate,

    SUM(
        CASE
            WHEN Class = 1 THEN Amount
            ELSE 0
        END
    ) AS Total_Fraud_Amount

FROM dbo.cc;
