USE CatchTheFraudDB;
GO

-- Query 8: query 7 with a net savings column
-- net savings = fraud amount caught - (alerts x review cost)
-- the review cost is read from model_info (the value given to train.py), it is not typed here

DECLARE @review_cost FLOAT = (SELECT TOP 1 review_cost FROM dbo.model_info);

WITH thresholds AS (
    SELECT threshold
    FROM (VALUES (0.1), (0.2), (0.3), (0.4), (0.5), (0.6), (0.7), (0.8), (0.9)) AS t(threshold)
),

results AS (
    SELECT
        t.threshold,
        SUM(CASE WHEN p.score >= t.threshold THEN 1 ELSE 0 END) AS alerts,
        SUM(CASE WHEN p.score >= t.threshold AND p.Class = 1 THEN 1 ELSE 0 END) AS true_positives,
        SUM(CASE WHEN p.score >= t.threshold AND p.Class = 0 THEN 1 ELSE 0 END) AS false_positives,
        SUM(CASE WHEN p.score < t.threshold AND p.Class = 1 THEN 1 ELSE 0 END) AS missed_frauds,
        SUM(CASE WHEN p.score >= t.threshold AND p.Class = 1 THEN p.Amount ELSE 0 END) AS fraud_amount_caught
    FROM dbo.cc_pred p
    CROSS JOIN thresholds t
    GROUP BY t.threshold
)

SELECT
    threshold,
    alerts,
    true_positives,
    false_positives,
    missed_frauds,
    CAST(1.0 * true_positives / NULLIF(alerts, 0) AS DECIMAL(10, 4)) AS precision_value,
    CAST(1.0 * true_positives / NULLIF(true_positives + missed_frauds, 0) AS DECIMAL(10, 4)) AS recall_value,
    fraud_amount_caught,
    alerts * @review_cost AS review_cost_total,
    fraud_amount_caught - alerts * @review_cost AS net_savings
FROM results
ORDER BY threshold;
GO


-- same numbers at the threshold chosen by train.py (it should match the Python output)

DECLARE @review_cost FLOAT = (SELECT TOP 1 review_cost FROM dbo.model_info);
DECLARE @chosen_threshold FLOAT = (SELECT TOP 1 threshold FROM dbo.model_info);

SELECT
    @chosen_threshold AS chosen_threshold,
    @review_cost AS review_cost,
    SUM(CASE WHEN score >= @chosen_threshold THEN 1 ELSE 0 END) AS alerts,
    SUM(CASE WHEN score >= @chosen_threshold AND Class = 1 THEN 1 ELSE 0 END) AS true_positives,
    SUM(CASE WHEN score >= @chosen_threshold AND Class = 0 THEN 1 ELSE 0 END) AS false_positives,
    SUM(CASE WHEN score < @chosen_threshold AND Class = 1 THEN 1 ELSE 0 END) AS missed_frauds,
    SUM(CASE WHEN Class = 1 THEN Amount ELSE 0 END) AS loss_with_no_model,
    SUM(CASE WHEN score >= @chosen_threshold AND Class = 1 THEN Amount ELSE 0 END)
        - SUM(CASE WHEN score >= @chosen_threshold THEN 1 ELSE 0 END) * @review_cost AS money_saved
FROM dbo.cc_pred;