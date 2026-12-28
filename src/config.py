import os
from pathlib import Path

# main folder of the project
BASE_DIR = Path(__file__).resolve().parents[1]

RAW_DATA_PATH = BASE_DIR / "data" / "raw" / "creditcard.csv"
MODEL_FOLDER = BASE_DIR / "models"
REPORT_FOLDER = BASE_DIR / "reports"

# same settings as the notebooks
RANDOM_STATE = 42
N_SPLITS = 5
SMOTE_RATIO = 0.02
SMOTE_K_NEIGHBORS = 5

# precision level asked in the problem statement
REQUIRED_PRECISION = 0.90

# number of bootstrap samples for the confidence interval
N_BOOTSTRAP = 1000

# final model chosen in the final notebook (SMOTE Only + XGBoost, with Time)
MODEL_NAME = "XGBoost"
STRATEGY_NAME = "SMOTE Only"

FEATURE_COLUMNS = ["Time"]
for i in range(1, 29):
    FEATURE_COLUMNS.append("V" + str(i))
FEATURE_COLUMNS.append("Amount")

# SQL Server settings, set them once as environment variables (see README)
# SQL_SERVER example: LAPTOP-EEJRKOIP\SQLEXPRESS01
SQL_SERVER = os.getenv("SQL_SERVER", r"LAPTOP-EEJRKOIP\SQLEXPRESS01")
SQL_DATABASE = os.getenv("SQL_DATABASE", "CatchTheFraudDB")
ODBC_DRIVER = os.getenv("ODBC_DRIVER", "ODBC Driver 18 for SQL Server")