USE CatchTheFraudDB;
GO

-- Query 7: alerts, true positives, false positives, missed frauds, precision and recall
-- for thresholds 0.1 to 0.9 (on the test predictions in cc_pred)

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
        SUM(CASE WHEN p.score < t.threshold AND p.Class = 1 THEN 1 ELSE 0 END) AS missed_frauds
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
    CAST(1.0 * true_positives / NULLIF(true_positives + missed_frauds, 0) AS DECIMAL(10, 4)) AS recall_value
FROM results
ORDER BY threshold;