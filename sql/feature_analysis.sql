USE CatchTheFraudDB;
GO

-- Query 5: the 5 V columns where the mean of fraud and genuine transactions is most different

WITH all_values AS (
    SELECT
        c.Class,
        f.feature_name,
        f.feature_value
    FROM dbo.cc c
    CROSS APPLY (VALUES
        ('V1', c.V1), ('V2', c.V2), ('V3', c.V3), ('V4', c.V4), ('V5', c.V5),
        ('V6', c.V6), ('V7', c.V7), ('V8', c.V8), ('V9', c.V9), ('V10', c.V10),
        ('V11', c.V11), ('V12', c.V12), ('V13', c.V13), ('V14', c.V14), ('V15', c.V15),
        ('V16', c.V16), ('V17', c.V17), ('V18', c.V18), ('V19', c.V19), ('V20', c.V20),
        ('V21', c.V21), ('V22', c.V22), ('V23', c.V23), ('V24', c.V24), ('V25', c.V25),
        ('V26', c.V26), ('V27', c.V27), ('V28', c.V28)
    ) AS f(feature_name, feature_value)
),

mean_by_class AS (
    SELECT
        feature_name,
        AVG(CASE WHEN Class = 1 THEN feature_value END) AS fraud_mean,
        AVG(CASE WHEN Class = 0 THEN feature_value END) AS genuine_mean
    FROM all_values
    GROUP BY feature_name
)

SELECT TOP 5
    feature_name,
    fraud_mean,
    genuine_mean,
    ABS(fraud_mean - genuine_mean) AS absolute_difference
FROM mean_by_class
ORDER BY absolute_difference DESC;