import json
import joblib
import pandas as pd

from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[2]

MODEL_PATH = BASE_DIR / "models/final_model.joblib"

METADATA_PATH = BASE_DIR / "models/model_metadata.json"


def score_transactions(input_path, output_path):

    input_path = Path(input_path)
    output_path = Path(output_path)

    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            "Trained model not found. Run train.py first."
        )

    if not METADATA_PATH.exists():
        raise FileNotFoundError(
            "Model metadata not found."
        )

    if not input_path.exists():
        raise FileNotFoundError(
            f"Input data not found: {input_path}"
        )

    model = joblib.load(MODEL_PATH)

    with open(METADATA_PATH, "r") as file:
        metadata = json.load(file)

    feature_columns = metadata["feature_columns"]

    threshold = metadata["optimal_threshold"]

    new_data = pd.read_csv(input_path)

    missing_columns = [
        col for col in feature_columns
        if col not in new_data.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing input columns: {missing_columns}"
        )

    if "row_number" not in new_data.columns:

        new_data.insert(
            0,
            "row_number",
            range(1, len(new_data) + 1)
        )

    scores = model.predict_proba(
        new_data[feature_columns]
    )[:, 1]

    result_df = new_data[
        ["row_number", "Time", "Amount"]
    ].copy()

    result_df["score"] = scores

    result_df["predicted_class"] = (
        result_df["score"] >= threshold
    ).astype(int)

    result_df["threshold_used"] = threshold

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    result_df.to_csv(
        output_path,
        index=False
    )

    print("New transaction scoring completed.")

    print("Total Transactions:", len(result_df))

    print(
        "Flagged Transactions:",
        result_df["predicted_class"].sum()
    )

    return result_df


if __name__ == "__main__":

    input_file = BASE_DIR / "data/new_transactions.csv"

    output_file = BASE_DIR / "data/predictions/new_transaction_scores.csv"

    result = score_transactions(
        input_file,
        output_file
    )

    print(result.head())
