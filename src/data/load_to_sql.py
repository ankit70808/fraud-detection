import os
import pandas as pd
import pyodbc

from pathlib import Path

from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL


BASE_DIR = Path(__file__).resolve().parents[2]

CLEAN_DATA_PATH = BASE_DIR / "data/processed/creditcard_clean.csv"

PREDICTION_PATH = BASE_DIR / "data/predictions/test_predictions.csv"


SQL_SERVER = os.getenv(
    "SQL_SERVER",
    r"LAPTOP-EEJRKOIP\SQLEXPRESS01"
)

SQL_DATABASE = os.getenv(
    "SQL_DATABASE",
    "CatchTheFraudDB"
)

ODBC_DRIVER = os.getenv(
    "ODBC_DRIVER",
    "ODBC Driver 18 for SQL Server"
)


def create_database_connection():

    available_drivers = pyodbc.drivers()

    if ODBC_DRIVER not in available_drivers:

        raise RuntimeError(
            f"{ODBC_DRIVER} is not installed. "
            f"Available drivers: {available_drivers}"
        )

    connection_string = (
        f"DRIVER={{{ODBC_DRIVER}}};"
        f"SERVER={SQL_SERVER};"
        f"DATABASE={SQL_DATABASE};"
        "Trusted_Connection=yes;"
        "TrustServerCertificate=yes;"
    )

    connection_url = URL.create(
        "mssql+pyodbc",
        query={
            "odbc_connect": connection_string
        }
    )

    engine = create_engine(
        connection_url,
        fast_executemany=True,
        pool_pre_ping=True
    )

    return engine


def test_connection(engine):

    with engine.connect() as connection:

        result = connection.execute(
            text("SELECT DB_NAME()")
        )

        database_name = result.scalar()

        print("Successfully connected to SQL Server.")

        print("Connected Database:", database_name)


def load_data_to_sql():

    if not CLEAN_DATA_PATH.exists():
        raise FileNotFoundError(
            "Cleaned dataset not found. Run train.py first."
        )

    if not PREDICTION_PATH.exists():
        raise FileNotFoundError(
            "Prediction file not found. Run train.py first."
        )

    cc_df = pd.read_csv(CLEAN_DATA_PATH)

    pred_df = pd.read_csv(PREDICTION_PATH)

    print("Cleaned Dataset Shape:", cc_df.shape)

    print("Prediction Dataset Shape:", pred_df.shape)

    engine = create_database_connection()

    try:

        test_connection(engine)

        with engine.connect() as connection:

            cc_exists = connection.execute(
                text(
                    "SELECT OBJECT_ID('dbo.cc', 'U')"
                )
            ).scalar()

            pred_exists = connection.execute(
                text(
                    "SELECT OBJECT_ID('dbo.cc_pred', 'U')"
                )
            ).scalar()

        if cc_exists is None or pred_exists is None:

            raise RuntimeError(
                "SQL tables not found. "
                "Run sql/01_create_tables.sql first."
            )

        with engine.begin() as connection:

            connection.execute(
                text("DELETE FROM dbo.cc_pred")
            )

            connection.execute(
                text("DELETE FROM dbo.cc")
            )

            cc_df.to_sql(
                name="cc",
                con=connection,
                schema="dbo",
                if_exists="append",
                index=False,
                chunksize=5000
            )

            print("Transaction data uploaded.")

            pred_df.to_sql(
                name="cc_pred",
                con=connection,
                schema="dbo",
                if_exists="append",
                index=False,
                chunksize=5000
            )

            print("Prediction data uploaded.")

        print("\nData loading completed successfully.")

    except Exception as error:

        print("Database loading failed:", error)

        raise

    finally:

        engine.dispose()


if __name__ == "__main__":

    load_data_to_sql()
