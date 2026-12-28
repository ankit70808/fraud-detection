import argparse
import json
import joblib
import numpy as np
import pandas as pd

from sklearn.model_selection import StratifiedKFold
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import average_precision_score
from sklearn.metrics import roc_auc_score
from xgboost import XGBClassifier
from imblearn.over_sampling import SMOTE

from src import config
from src.data.preprocessing import load_clean_data, split_data
from src.evaluation.metrics import recall_at_precision, bootstrap_ap_ci
from src.evaluation.cost_analysis import cost_table, choose_threshold


def train_model(X_part, y_part):

    # scaling, the scaler learns only from the training part
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X_part)

    # SMOTE only on the training part (never on validation or test)
    smote = SMOTE(sampling_strategy=config.SMOTE_RATIO,
                  k_neighbors=config.SMOTE_K_NEIGHBORS,
                  random_state=config.RANDOM_STATE)
    X_scaled, y_fit = smote.fit_resample(X_scaled, y_part)

    model = XGBClassifier(n_estimators=300, max_depth=4, learning_rate=0.05, subsample=0.8,
                          colsample_bytree=0.8, random_state=config.RANDOM_STATE, n_jobs=-1)
    model.fit(X_scaled, y_fit)

    return model, scaler


def get_scores(model, scaler, X_part):
    X_scaled = scaler.transform(X_part)
    scores = model.predict_proba(X_scaled)[:, 1]
    return scores


def get_heldout_scores(pool_df):
    # every row is scored by a model that did not see that row (cross validation)
    X_pool = pool_df[config.FEATURE_COLUMNS]
    y_pool = pool_df["Class"]

    skf = StratifiedKFold(n_splits=config.N_SPLITS, shuffle=True, random_state=config.RANDOM_STATE)

    pool_scores = np.zeros(len(pool_df))

    for fold_train_index, fold_val_index in skf.split(X_pool, y_pool):
        model, scaler = train_model(X_pool.iloc[fold_train_index], y_pool.iloc[fold_train_index])
        pool_scores[fold_val_index] = get_scores(model, scaler, X_pool.iloc[fold_val_index])

    return pool_scores


def main():
    parser = argparse.ArgumentParser(description="Train the final fraud model")
    parser.add_argument("--review_cost", type=float, required=True,
                        help="review cost per alert (business assumption)")
    args = parser.parse_args()
    review_cost = args.review_cost

    config.MODEL_FOLDER.mkdir(exist_ok=True)
    config.REPORT_FOLDER.mkdir(exist_ok=True)

    # step 1: data
    print("Step 1: loading data")
    df = load_clean_data()
    train_val_df, train_df, val_df, test_df = split_data(df)
    print("Train:", len(train_df), "| Validation:", len(val_df), "| Test:", len(test_df))

    # step 2: final model, trained on the training data
    print("Step 2: training the final model")
    model, scaler = train_model(train_df[config.FEATURE_COLUMNS], train_df["Class"])

    # step 3: threshold from held-out scores of train + validation data
    print("Step 3: choosing the threshold (cross validation, takes some time)")
    pool_scores = get_heldout_scores(train_val_df)
    thresholds = np.arange(1, 100) / 100

    pool_costs = cost_table(train_val_df["Class"], pool_scores, train_val_df["Amount"], thresholds, review_cost)
    best_threshold = choose_threshold(pool_costs)
    print("Chosen threshold:", best_threshold)

    # step 4: test data is used once
    print("Step 4: checking on the test data")
    test_y = test_df["Class"].to_numpy()
    test_amount = test_df["Amount"].to_numpy()
    test_scores = get_scores(model, scaler, test_df[config.FEATURE_COLUMNS])

    test_result = cost_table(test_y, test_scores, test_amount, [best_threshold], review_cost)
    test_row = test_result.iloc[0]

    test_ap = average_precision_score(test_y, test_scores)
    ci_low, ci_high = bootstrap_ap_ci(test_y, test_scores, config.N_BOOTSTRAP, config.RANDOM_STATE)
    test_roc = roc_auc_score(test_y, test_scores)
    test_recall_90 = recall_at_precision(test_y, test_scores, config.REQUIRED_PRECISION)
    no_model_loss = test_amount[test_y == 1].sum()

    print("Test AP:", round(test_ap, 4), "| 95% interval:", round(ci_low, 4), "to", round(ci_high, 4))
    print("Alerts:", test_row["Alerts"], "| TP:", test_row["TP"], "| FP:", test_row["FP"], "| FN:", test_row["FN"])
    print("Loss with no model:", round(no_model_loss, 2))
    print("Money saved:", round(test_row["Net_Savings"], 2))

    # step 5: save everything
    print("Step 5: saving files")
    joblib.dump(model, config.MODEL_FOLDER / "final_model.joblib")
    joblib.dump(scaler, config.MODEL_FOLDER / "final_scaler.joblib")

    model_info = {
        "model_name": config.MODEL_NAME,
        "strategy": config.STRATEGY_NAME,
        "feature_columns": config.FEATURE_COLUMNS,
        "review_cost": review_cost,
        "threshold": float(best_threshold),
        "test_ap": float(test_ap),
        "test_ap_ci_low": float(ci_low),
        "test_ap_ci_high": float(ci_high),
        "test_roc_auc": float(test_roc),
        "test_recall_at_90_precision": float(test_recall_90),
        "test_alerts": int(test_row["Alerts"]),
        "test_true_positives": int(test_row["TP"]),
        "test_false_positives": int(test_row["FP"]),
        "test_missed_frauds": int(test_row["FN"]),
        "no_model_loss": float(no_model_loss),
        "money_saved": float(test_row["Net_Savings"])
    }

    with open(config.MODEL_FOLDER / "model_info.json", "w") as file:
        json.dump(model_info, file, indent=4)

    # test predictions for the cc_pred table in SQL
    pred_df = test_df[["row_number", "Time", "Amount", "Class"]].copy()
    pred_df["score"] = test_scores
    pred_df = pred_df.sort_values(by="row_number")
    pred_df.to_csv(config.REPORT_FOLDER / "cc_pred.csv", index=False)

    print("Done")


if __name__ == "__main__":
    main()