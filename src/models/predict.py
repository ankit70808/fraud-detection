import argparse
import json
import joblib
import pandas as pd

from src import config


def score_transactions(input_path, output_path):
    model = joblib.load(config.MODEL_FOLDER / "final_model.joblib")
    scaler = joblib.load(config.MODEL_FOLDER / "final_scaler.joblib")

    with open(config.MODEL_FOLDER / "model_info.json") as file:
        model_info = json.load(file)

    feature_columns = model_info["feature_columns"]
    threshold = model_info["threshold"]

    df = pd.read_csv(input_path)

    # all feature columns (including Time) must be present in the file
    missing_columns = []
    for column in feature_columns:
        if column not in df.columns:
            missing_columns.append(column)

    if len(missing_columns) > 0:
        raise ValueError("These columns are missing in the input file: " + str(missing_columns))

    X_scaled = scaler.transform(df[feature_columns])
    df["score"] = model.predict_proba(X_scaled)[:, 1]
    df["alert"] = (df["score"] >= threshold).astype(int)

    df.to_csv(output_path, index=False)

    print("Transactions scored:", len(df))
    print("Threshold used:", threshold)
    print("Alerts raised:", df["alert"].sum())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Score new transactions with the final model")
    parser.add_argument("--input", required=True, help="csv file with Time, V1 to V28 and Amount")
    parser.add_argument("--output", required=True, help="csv file where scores and alerts are saved")
    args = parser.parse_args()

    score_transactions(args.input, args.output)