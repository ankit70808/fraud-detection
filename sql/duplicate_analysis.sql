USE CatchTheFraudDB;


SELECT

    [Time],

    Amount,

    V1,

    COUNT(*) AS Duplicate_Count

FROM dbo.cc

GROUP BY

    [Time],

    Amount,

    V1

HAVING COUNT(*) > 1

ORDER BY Duplicate_Count DESC;
