import pandas as pd

from pathlib import Path
from sklearn.model_selection import train_test_split


V_COLUMNS = []

for i in range(1, 29):
    V_COLUMNS.append("V" + str(i))

FEATURE_COLUMNS = ["Time"] + V_COLUMNS + ["Amount"]


def load_and_clean_data(raw_path, output_path=None):

    raw_path = Path(raw_path)

    if not raw_path.exists():
        raise FileNotFoundError(
            f"Dataset not found: {raw_path}"
        )

    df = pd.read_csv(raw_path)

    required_columns = FEATURE_COLUMNS + ["Class"]

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing columns: {missing_columns}"
        )

    if df[required_columns].isnull().sum().sum() > 0:
        raise ValueError(
            "Missing values found. Check the dataset."
        )

    if not df["Class"].isin([0, 1]).all():
        raise ValueError(
            "Class column must contain only 0 and 1."
        )

    df.insert(
        0,
        "row_number",
        range(1, len(df) + 1)
    )

    original_count = len(df)

    df_clean = df.drop_duplicates(
        subset=required_columns,
        keep="first"
    ).copy()

    removed_count = original_count - len(df_clean)

    print("Original Records:", original_count)
    print("Cleaned Records:", len(df_clean))
    print("Removed Duplicates:", removed_count)

    if output_path is not None:

        output_path = Path(output_path)

        output_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        df_clean.to_csv(
            output_path,
            index=False
        )

        print("Cleaned dataset saved:", output_path)

    return df_clean


def split_data(df, random_state=42):

    train_val_df, test_df = train_test_split(
        df,
        test_size=0.20,
        random_state=random_state,
        stratify=df["Class"]
    )

    train_df, val_df = train_test_split(
        train_val_df,
        test_size=0.25,
        random_state=random_state,
        stratify=train_val_df["Class"]
    )

    X_train = train_df[FEATURE_COLUMNS]
    y_train = train_df["Class"]

    X_val = val_df[FEATURE_COLUMNS]
    y_val = val_df["Class"]

    X_test = test_df[FEATURE_COLUMNS]
    y_test = test_df["Class"]

    print("\nData splitting completed.")

    print("Training Records:", len(train_df))
    print("Validation Records:", len(val_df))
    print("Testing Records:", len(test_df))

    return (
        train_df,
        val_df,
        test_df,
        X_train,
        X_val,
        X_test,
        y_train,
        y_val,
        y_test
    )
