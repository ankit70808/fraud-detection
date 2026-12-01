USE CatchTheFraudDB;


WITH FeatureData AS (

    SELECT

        v.feature_name,

        v.feature_value,

        c.Class

    FROM dbo.cc c

    CROSS APPLY (

        VALUES

        ('V1', CAST(c.V1 AS FLOAT)),
        ('V2', CAST(c.V2 AS FLOAT)),
        ('V3', CAST(c.V3 AS FLOAT)),
        ('V4', CAST(c.V4 AS FLOAT)),
        ('V5', CAST(c.V5 AS FLOAT)),
        ('V6', CAST(c.V6 AS FLOAT)),
        ('V7', CAST(c.V7 AS FLOAT)),
        ('V8', CAST(c.V8 AS FLOAT)),
        ('V9', CAST(c.V9 AS FLOAT)),
        ('V10', CAST(c.V10 AS FLOAT)),
        ('V11', CAST(c.V11 AS FLOAT)),
        ('V12', CAST(c.V12 AS FLOAT)),
        ('V13', CAST(c.V13 AS FLOAT)),
        ('V14', CAST(c.V14 AS FLOAT)),
        ('V15', CAST(c.V15 AS FLOAT)),
        ('V16', CAST(c.V16 AS FLOAT)),
        ('V17', CAST(c.V17 AS FLOAT)),
        ('V18', CAST(c.V18 AS FLOAT)),
        ('V19', CAST(c.V19 AS FLOAT)),
        ('V20', CAST(c.V20 AS FLOAT)),
        ('V21', CAST(c.V21 AS FLOAT)),
        ('V22', CAST(c.V22 AS FLOAT)),
        ('V23', CAST(c.V23 AS FLOAT)),
        ('V24', CAST(c.V24 AS FLOAT)),
        ('V25', CAST(c.V25 AS FLOAT)),
        ('V26', CAST(c.V26 AS FLOAT)),
        ('V27', CAST(c.V27 AS FLOAT)),
        ('V28', CAST(c.V28 AS FLOAT))

    ) v(feature_name, feature_value)

),

FeatureMeans AS (

    SELECT

        feature_name,

        AVG(
            CASE
                WHEN Class = 0 THEN feature_value
            END
        ) AS Genuine_Mean,

        AVG(
            CASE
                WHEN Class = 1 THEN feature_value
            END
        ) AS Fraud_Mean

    FROM FeatureData

    GROUP BY feature_name

)


SELECT TOP 5

    feature_name,

    Genuine_Mean,

    Fraud_Mean,

    ABS(
        Fraud_Mean - Genuine_Mean
    ) AS Absolute_Mean_Difference

FROM FeatureMeans

ORDER BY Absolute_Mean_Difference DESC;
