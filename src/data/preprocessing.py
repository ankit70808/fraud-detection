import pandas as pd

from sklearn.model_selection import train_test_split

from src import config


def load_raw_data(path=config.RAW_DATA_PATH):
    df = pd.read_csv(path)

    # row number is needed later for SQL and Power BI
    df.insert(0, "row_number", range(1, len(df) + 1))

    # is_duplicate = 1 means the row is a repeat of an earlier row (all values are the same)
    columns_to_check = df.columns[1:]
    df["is_duplicate"] = df.duplicated(subset=columns_to_check, keep="first").astype(int)

    return df


def load_clean_data(path=config.RAW_DATA_PATH):
    df = load_raw_data(path)

    # duplicate rows are removed (the same transaction should not be in train and test both)
    df = df[df["is_duplicate"] == 0]
    df = df.drop(columns="is_duplicate")

    return df


def split_data(df):
    # 60% train, 20% validation, 20% test
    # first 20% is kept aside as test, then 25% of the remaining 80% is validation
    train_val_df, test_df = train_test_split(
        df, test_size=0.20, stratify=df["Class"], random_state=config.RANDOM_STATE
    )

    train_df, val_df = train_test_split(
        train_val_df, test_size=0.25, stratify=train_val_df["Class"], random_state=config.RANDOM_STATE
    )

    return train_val_df, train_df, val_df, test_df