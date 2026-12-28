USE CatchTheFraudDB;
GO

-- run this after load_to_sql.py, the values should match the notebooks and train.py output

SELECT 'cc rows' AS check_name, COUNT(*) AS value
FROM dbo.cc

UNION ALL

SELECT 'cc frauds', SUM(CASE WHEN Class = 1 THEN 1 ELSE 0 END)
FROM dbo.cc

UNION ALL

SELECT 'cc rows marked as duplicate', SUM(CAST(is_duplicate AS INT))
FROM dbo.cc

UNION ALL

SELECT 'cc_pred rows', COUNT(*)
FROM dbo.cc_pred

UNION ALL

SELECT 'cc_pred frauds', SUM(CASE WHEN Class = 1 THEN 1 ELSE 0 END)
FROM dbo.cc_pred

UNION ALL

-- these two should be 0
SELECT 'cc_pred rows that are duplicates in cc', COUNT(*)
FROM dbo.cc_pred p
JOIN dbo.cc c ON p.[row_number] = c.[row_number]
WHERE c.is_duplicate = 1

UNION ALL

SELECT 'cc_pred rows with different Amount or Class than cc', COUNT(*)
FROM dbo.cc_pred p
JOIN dbo.cc c ON p.[row_number] = c.[row_number]
WHERE p.Amount <> c.Amount OR p.Class <> c.Class

UNION ALL

SELECT 'model_info rows', COUNT(*)
FROM dbo.model_info;