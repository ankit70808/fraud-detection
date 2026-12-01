USE CatchTheFraudDB;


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

ThresholdResults AS (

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
                THEN 1 ELSE 0
            END
        ) AS True_Positives,

        SUM(
            CASE
                WHEN p.score >= t.threshold
                AND p.Class = 0
                THEN 1 ELSE 0
            END
        ) AS False_Positives,

        SUM(
            CASE
                WHEN p.score < t.threshold
                AND p.Class = 1
                THEN 1 ELSE 0
            END
        ) AS Missed_Frauds

    FROM dbo.cc_pred p

    CROSS JOIN Thresholds t

    GROUP BY t.threshold

)


SELECT

    threshold,

    Alerts,

    True_Positives,

    False_Positives,

    Missed_Frauds,

    CAST(

        1.0 * True_Positives /
        NULLIF(Alerts, 0)

        AS DECIMAL(10, 4)

    ) AS Precision,

    CAST(

        1.0 * True_Positives /
        NULLIF(
            True_Positives + Missed_Frauds,
            0
        )

        AS DECIMAL(10, 4)

    ) AS Recall

FROM ThresholdResults

ORDER BY threshold;
