USE CatchTheFraudDB;


DECLARE @ReviewCost DECIMAL(18, 2) = 5;


WITH Thresholds AS (

    SELECT threshold

    FROM (

        VALUES

        (0.10),
        (0.20),
        (0.30),
        (0.40),
        (0.50),
        (0.60),
        (0.70),
        (0.80),
        (0.90)

    ) AS t(threshold)

),

SavingsAnalysis AS (

    SELECT

        t.threshold,

        SUM(
            CASE
                WHEN p.score >= t.threshold
                THEN 1 ELSE 0
            END
        ) AS Alerts,

        SUM(
            CASE
                WHEN p.score >= t.threshold
                AND p.Class = 1
                THEN p.Amount ELSE 0
            END
        ) AS Fraud_Amount_Caught,

        SUM(
            CASE
                WHEN p.score < t.threshold
                AND p.Class = 1
                THEN p.Amount ELSE 0
            END
        ) AS Missed_Fraud_Amount

    FROM dbo.cc_pred p

    CROSS JOIN Thresholds t

    GROUP BY t.threshold

)


SELECT

    threshold,

    Alerts,

    Fraud_Amount_Caught,

    Missed_Fraud_Amount,

    Alerts * @ReviewCost AS Review_Cost,

    Missed_Fraud_Amount +
    (Alerts * @ReviewCost) AS Total_Model_Cost,

    Fraud_Amount_Caught -
    (Alerts * @ReviewCost) AS Net_Savings

FROM SavingsAnalysis

ORDER BY threshold;
