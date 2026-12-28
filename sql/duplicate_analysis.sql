USE CatchTheFraudDB;
GO

-- Query 6, part 1: transactions that repeat (same Time, Amount and V1)

SELECT
    [Time],
    Amount,
    V1,
    COUNT(*) AS times_repeated
FROM dbo.cc
GROUP BY [Time], Amount, V1
HAVING COUNT(*) > 1
ORDER BY times_repeated DESC, [Time];
GO


-- part 2: summary, and how it compares with the is_duplicate flag (rows that are exactly the same in all columns)

WITH repeated AS (
    SELECT COUNT(*) AS rows_in_group
    FROM dbo.cc
    GROUP BY [Time], Amount, V1
    HAVING COUNT(*) > 1
)

SELECT
    (SELECT COUNT(*) FROM repeated) AS repeated_groups,
    (SELECT SUM(rows_in_group - 1) FROM repeated) AS extra_rows_by_time_amount_v1,
    (SELECT SUM(CAST(is_duplicate AS INT)) FROM dbo.cc) AS extra_rows_by_all_columns,
    (SELECT SUM(CAST(is_duplicate AS INT)) FROM dbo.cc WHERE Class = 1) AS duplicate_rows_that_are_fraud;