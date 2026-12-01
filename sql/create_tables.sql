IF DB_ID('CatchTheFraudDB') IS NULL
BEGIN
    CREATE DATABASE CatchTheFraudDB;
END;
GO


USE CatchTheFraudDB;
GO


IF OBJECT_ID('dbo.cc', 'U') IS NULL
BEGIN

    CREATE TABLE dbo.cc (

        row_number BIGINT NOT NULL PRIMARY KEY,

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

        CONSTRAINT CK_cc_Class
        CHECK (Class IN (0, 1))

    );

END;
GO


IF OBJECT_ID('dbo.cc_pred', 'U') IS NULL
BEGIN

    CREATE TABLE dbo.cc_pred (

        row_number BIGINT NOT NULL PRIMARY KEY,

        [Time] FLOAT NOT NULL,

        Amount DECIMAL(18, 2) NOT NULL,

        Class TINYINT NOT NULL,

        score FLOAT NOT NULL,

        CONSTRAINT CK_cc_pred_Class
        CHECK (Class IN (0, 1)),

        CONSTRAINT CK_cc_pred_Score
        CHECK (score >= 0 AND score <= 1),

        CONSTRAINT FK_cc_pred_cc
        FOREIGN KEY (row_number)
        REFERENCES dbo.cc(row_number)

    );

END;
GO


SELECT TABLE_NAME

FROM INFORMATION_SCHEMA.TABLES

WHERE TABLE_TYPE = 'BASE TABLE';
GO
