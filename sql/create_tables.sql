IF DB_ID('CatchTheFraudDB') IS NULL
    CREATE DATABASE CatchTheFraudDB;
GO

USE CatchTheFraudDB;
GO

-- old tables are deleted first (cc_pred first, because it has a foreign key to cc)
-- after running this file, run src/data/load_to_sql.py to fill the tables again
IF OBJECT_ID('dbo.cc_pred', 'U') IS NOT NULL DROP TABLE dbo.cc_pred;
IF OBJECT_ID('dbo.cc', 'U') IS NOT NULL DROP TABLE dbo.cc;
IF OBJECT_ID('dbo.model_info', 'U') IS NOT NULL DROP TABLE dbo.model_info;
GO


-- all 284,807 transactions of the dataset
-- is_duplicate = 1 means the row is a repeat of an earlier row (these rows are not used for the model)
CREATE TABLE dbo.cc (
    [row_number] INT NOT NULL PRIMARY KEY,
    [Time] FLOAT NOT NULL,
    V1 FLOAT NOT NULL,
    V2 FLOAT NOT NULL,
    V3 FLOAT NOT NULL,
    V4 FLOAT NOT NULL,
    V5 FLOAT NOT NULL,
    V6 FLOAT NOT NULL,
    V7 FLOAT NOT NULL,
    V8 FLOAT NOT NULL,
    V9 FLOAT NOT NULL,
    V10 FLOAT NOT NULL,
    V11 FLOAT NOT NULL,
    V12 FLOAT NOT NULL,
    V13 FLOAT NOT NULL,
    V14 FLOAT NOT NULL,
    V15 FLOAT NOT NULL,
    V16 FLOAT NOT NULL,
    V17 FLOAT NOT NULL,
    V18 FLOAT NOT NULL,
    V19 FLOAT NOT NULL,
    V20 FLOAT NOT NULL,
    V21 FLOAT NOT NULL,
    V22 FLOAT NOT NULL,
    V23 FLOAT NOT NULL,
    V24 FLOAT NOT NULL,
    V25 FLOAT NOT NULL,
    V26 FLOAT NOT NULL,
    V27 FLOAT NOT NULL,
    V28 FLOAT NOT NULL,
    Amount DECIMAL(18, 2) NOT NULL,
    Class TINYINT NOT NULL,
    is_duplicate BIT NOT NULL,

    CONSTRAINT CK_cc_Class CHECK (Class IN (0, 1)),
    CONSTRAINT CK_cc_Amount CHECK (Amount >= 0)
);
GO


-- model scores of the test data (20% of the cleaned data)
CREATE TABLE dbo.cc_pred (
    [row_number] INT NOT NULL PRIMARY KEY,
    [Time] FLOAT NOT NULL,
    Amount DECIMAL(18, 2) NOT NULL,
    Class TINYINT NOT NULL,
    score FLOAT NOT NULL,

    CONSTRAINT CK_cc_pred_Class CHECK (Class IN (0, 1)),
    CONSTRAINT CK_cc_pred_score CHECK (score >= 0 AND score <= 1),
    CONSTRAINT FK_cc_pred_cc FOREIGN KEY ([row_number]) REFERENCES dbo.cc([row_number])
);
GO


-- settings of the final model, saved by train.py (one row)
-- the SQL queries read the review cost from here, so it is not typed again
CREATE TABLE dbo.model_info (
    model_name VARCHAR(50) NOT NULL,
    strategy VARCHAR(50) NOT NULL,
    review_cost FLOAT NOT NULL,
    threshold FLOAT NOT NULL
);
GO


SELECT TABLE_NAME
FROM INFORMATION_SCHEMA.TABLES
WHERE TABLE_TYPE = 'BASE TABLE';
GO