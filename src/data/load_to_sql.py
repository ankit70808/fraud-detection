import json
import pandas as pd
import pyodbc

from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

from src import config
from src.data.preprocessing import load_raw_data


def read_files():
    prediction_path = config.REPORT_FOLDER / "cc_pred.csv"
    info_path = config.MODEL_FOLDER / "model_info.json"

    if not prediction_path.exists() or not info_path.exists():
        raise FileNotFoundError("cc_pred.csv or model_info.json not found. Run train.py first.")

    # all 284,807 rows, with row_number and is_duplicate
    cc_df = load_raw_data()

    pred_df = pd.read_csv(prediction_path)

    with open(info_path) as file:
        model_info = json.load(file)

    info_df = pd.DataFrame([{
        "model_name": model_info["model_name"],
        "strategy": model_info["strategy"],
        "review_cost": model_info["review_cost"],
        "threshold": model_info["threshold"]
    }])

    return cc_df, pred_df, info_df


def check_data(cc_df, pred_df):
    # every prediction must belong to a row of cc
    not_in_cc = ~pred_df["row_number"].isin(cc_df["row_number"])
    if not_in_cc.sum() > 0:
        raise ValueError("Some rows of cc_pred are not present in cc.")

    # predictions are only made for cleaned data, so no duplicate row should be there
    duplicate_numbers = cc_df.loc[cc_df["is_duplicate"] == 1, "row_number"]
    if pred_df["row_number"].isin(duplicate_numbers).sum() > 0:
        raise ValueError("cc_pred contains rows that are marked as duplicate in cc.")


def create_database_connection():
    available_drivers = pyodbc.drivers()

    if config.ODBC_DRIVER not in available_drivers:
        raise RuntimeError(config.ODBC_DRIVER + " is not installed. Available drivers: " + str(available_drivers))

    connection_string = (
        "DRIVER={" + config.ODBC_DRIVER + "};"
        "SERVER=" + config.SQL_SERVER + ";"
        "DATABASE=" + config.SQL_DATABASE + ";"
        "Trusted_Connection=yes;"
        "TrustServerCertificate=yes;"
    )

    connection_url = URL.create("mssql+pyodbc", query={"odbc_connect": connection_string})

    return create_engine(connection_url, fast_executemany=True)


def check_tables(connection):
    for table_name in ["cc", "cc_pred", "model_info"]:
        table_id = connection.execute(text("SELECT OBJECT_ID('dbo." + table_name + "', 'U')")).scalar()
        if table_id is None:
            raise RuntimeError("Table " + table_name + " not found. Run sql/create_tables.sql first.")

    # old version of the cc table did not have this column
    column_length = connection.execute(text("SELECT COL_LENGTH('dbo.cc', 'is_duplicate')")).scalar()
    if column_length is None:
        raise RuntimeError("Table cc has the old structure. Run sql/create_tables.sql again.")


def upload_data(connection, cc_df, pred_df, info_df):
    # cc_pred has a foreign key to cc, so it is deleted first and loaded last
    connection.execute(text("DELETE FROM dbo.cc_pred"))
    connection.execute(text("DELETE FROM dbo.cc"))
    connection.execute(text("DELETE FROM dbo.model_info"))

    cc_df.to_sql("cc", connection, schema="dbo", if_exists="append", index=False, chunksize=5000)
    print("cc uploaded:", len(cc_df), "rows")

    pred_df.to_sql("cc_pred", connection, schema="dbo", if_exists="append", index=False, chunksize=5000)
    print("cc_pred uploaded:", len(pred_df), "rows")

    info_df.to_sql("model_info", connection, schema="dbo", if_exists="append", index=False)
    print("model_info uploaded")


def main():
    cc_df, pred_df, info_df = read_files()
    check_data(cc_df, pred_df)

    print("cc:", cc_df.shape, "| duplicates flagged:", cc_df["is_duplicate"].sum())
    print("cc_pred:", pred_df.shape)

    engine = create_database_connection()

    try:
        with engine.begin() as connection:
            check_tables(connection)
            upload_data(connection, cc_df, pred_df, info_df)

        print("Data loading completed. Now run sql/data_checks.sql in SSMS.")

    finally:
        engine.dispose()


if __name__ == "__main__":
    main()