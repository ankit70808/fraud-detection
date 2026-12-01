import json
import joblib
import numpy as np
import pandas as pd

from pathlib import Path

from sklearn.base import clone
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline

from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.ensemble import IsolationForest

from sklearn.model_selection import StratifiedKFold
from sklearn.utils.class_weight import compute_sample_weight

from src.data.preprocessing import (
    load_and_clean_data,
    split_data,
    FEATURE_COLUMNS
)

from src.evaluation.metrics import (
    calculate_ranking_metrics,
    bootstrap_ap_ci,
    recall_at_min_precision
)

from src.evaluation.cost_analysis import (
    calculate_threshold_metrics,
    find_best_threshold
)


BASE_DIR = Path(__file__).resolve().parents[2]

RAW_DATA_PATH = BASE_DIR / "data/raw/creditcard.csv"

CLEAN_DATA_PATH = BASE_DIR / "data/processed/creditcard_clean.csv"

PREDICTION_PATH = BASE_DIR / "data/predictions/test_predictions.csv"

MODEL_PATH = BASE_DIR / "models/final_model.joblib"

METADATA_PATH = BASE_DIR / "models/model_metadata.json"

REPORT_FOLDER = BASE_DIR / "reports"


RANDOM_STATE = 42
REVIEW_COST = 5


def create_models():

    models = {

        "Logistic Regression": Pipeline([
            ("scaler", StandardScaler()),

            ("model", LogisticRegression(
                class_weight="balanced",
                max_iter=1000,
                random_state=RANDOM_STATE
            ))
        ]),

        "Random Forest": RandomForestClassifier(
            n_estimators=100,
            max_depth=12,
            min_samples_leaf=2,
            class_weight="balanced_subsample",
            random_state=RANDOM_STATE,
            n_jobs=-1
        ),

        "Gradient Boosting": HistGradientBoostingClassifier(
            max_iter=150,
            learning_rate=0.1,
            max_leaf_nodes=15,
            l2_regularization=1.0,
            random_state=RANDOM_STATE
        )

    }

    return models


def train_model(model, model_name, X_data, y_data):

    if model_name == "Gradient Boosting":

        sample_weights = compute_sample_weight(
            class_weight="balanced",
            y=y_data
        )

        model.fit(
            X_data,
            y_data,
            sample_weight=sample_weights
        )

    else:

        model.fit(
            X_data,
            y_data
        )

    return model


def evaluate_cross_validation(
    model,
    model_name,
    X_data,
    y_data
):

    cv = StratifiedKFold(
        n_splits=5,
        shuffle=True,
        random_state=RANDOM_STATE
    )

    ap_scores = []
    roc_scores = []

    for fold, (train_index, val_index) in enumerate(
        cv.split(X_data, y_data),
        start=1
    ):

        X_fold_train = X_data.iloc[train_index]
        X_fold_val = X_data.iloc[val_index]

        y_fold_train = y_data.iloc[train_index]
        y_fold_val = y_data.iloc[val_index]

        current_model = clone(model)

        train_model(
            current_model,
            model_name,
            X_fold_train,
            y_fold_train
        )

        scores = current_model.predict_proba(
            X_fold_val
        )[:, 1]

        metric_results = calculate_ranking_metrics(
            y_fold_val,
            scores
        )

        ap_scores.append(
            metric_results["Average_Precision"]
        )

        roc_scores.append(
            metric_results["ROC_AUC"]
        )

        print(
            f"{model_name} | Fold {fold} | "
            f"AP: {ap_scores[-1]:.4f} | "
            f"ROC-AUC: {roc_scores[-1]:.4f}"
        )

    return {
        "Model": model_name,
        "Mean_AP": np.mean(ap_scores),
        "AP_Std": np.std(ap_scores),
        "Mean_ROC_AUC": np.mean(roc_scores)
    }


def main():

    REPORT_FOLDER.mkdir(
        parents=True,
        exist_ok=True
    )

    MODEL_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    PREDICTION_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    df = load_and_clean_data(
        RAW_DATA_PATH,
        CLEAN_DATA_PATH
    )

    (
        train_df,
        val_df,
        test_df,
        X_train,
        X_val,
        X_test,
        y_train,
        y_val,
        y_test
    ) = split_data(df)

    print("\nData preparation completed.")

    models = create_models()

    print("\nStarting Cross-Validation...\n")

    cv_results = []

    for model_name, model in models.items():

        result = evaluate_cross_validation(
            model,
            model_name,
            X_train,
            y_train
        )

        cv_results.append(result)

    cv_results_df = pd.DataFrame(cv_results)

    print("\nTraining models on complete training data...")

    trained_models = {}

    validation_results = []

    for model_name, model in models.items():

        current_model = clone(model)

        current_model = train_model(
            current_model,
            model_name,
            X_train,
            y_train
        )

        val_scores = current_model.predict_proba(
            X_val
        )[:, 1]

        metrics = calculate_ranking_metrics(
            y_val,
            val_scores
        )

        trained_models[model_name] = current_model

        validation_results.append({
            "Model": model_name,
            "Validation_AP": metrics["Average_Precision"],
            "Validation_ROC_AUC": metrics["ROC_AUC"]
        })

    validation_results_df = pd.DataFrame(
        validation_results
    )

    print("\nTraining Isolation Forest...")

    isolation_model = IsolationForest(
        n_estimators=200,
        contamination="auto",
        random_state=RANDOM_STATE,
        n_jobs=-1
    )

    isolation_model.fit(X_train)

    isolation_val_scores = -isolation_model.decision_function(
        X_val
    )

    isolation_metrics = calculate_ranking_metrics(
        y_val,
        isolation_val_scores
    )

    validation_results_df = pd.concat([
        validation_results_df,

        pd.DataFrame([{
            "Model": "Isolation Forest",
            "Validation_AP": isolation_metrics["Average_Precision"],
            "Validation_ROC_AUC": isolation_metrics["ROC_AUC"]
        }])

    ], ignore_index=True)

    comparison_df = cv_results_df.merge(
        validation_results_df,
        on="Model",
        how="outer"
    )

    comparison_df = comparison_df.sort_values(
        by="Validation_AP",
        ascending=False
    )

    comparison_df.to_csv(
        REPORT_FOLDER / "model_comparison.csv",
        index=False
    )

    print("\nModel Comparison:")

    print(comparison_df)

    supervised_results = validation_results_df[
        validation_results_df["Model"].isin(models.keys())
    ]

    best_model_name = supervised_results.loc[
        supervised_results["Validation_AP"].idxmax(),
        "Model"
    ]

    final_model = trained_models[best_model_name]

    print("\nSelected Model:", best_model_name)

    val_scores = final_model.predict_proba(
        X_val
    )[:, 1]

    val_amounts = val_df["Amount"].values

    val_actual = y_val.values

    thresholds = np.round(
        np.arange(0.01, 1.00, 0.01),
        2
    )

    threshold_results_df = calculate_threshold_metrics(
        val_actual,
        val_scores,
        val_amounts,
        thresholds,
        REVIEW_COST
    )

    threshold_results_df.to_csv(
        REPORT_FOLDER / "threshold_analysis_validation.csv",
        index=False
    )

    best_result = find_best_threshold(
        threshold_results_df
    )

    best_threshold = float(
        best_result["Threshold"]
    )

    print("\nOptimal Threshold:", best_threshold)

    print(
        "Validation Expected Cost:",
        best_result["Total_Cost"]
    )

    print(
        "Validation Net Savings:",
        best_result["Net_Savings"]
    )

    result_90_precision = recall_at_min_precision(
        y_val,
        val_scores,
        min_precision=0.90
    )

    print("\nEvaluating on Test Dataset...")

    test_scores = final_model.predict_proba(
        X_test
    )[:, 1]

    test_actual = y_test.values

    test_amounts = test_df["Amount"].values

    test_predictions = (
        test_scores >= best_threshold
    ).astype(int)

    ranking_metrics = calculate_ranking_metrics(
        y_test,
        test_scores
    )

    lower_ci, upper_ci = bootstrap_ap_ci(
        y_test,
        test_scores,
        n_iterations=1000,
        random_state=RANDOM_STATE
    )

    test_cost_results = calculate_threshold_metrics(
        test_actual,
        test_scores,
        test_amounts,
        [best_threshold],
        REVIEW_COST
    )

    test_cost = test_cost_results.iloc[0]

    if result_90_precision is not None:

        threshold_90 = result_90_precision["Threshold"]

        predictions_90 = (
            test_scores >= threshold_90
        ).astype(int)

        from sklearn.metrics import precision_score, recall_score

        test_precision_90 = precision_score(
            test_actual,
            predictions_90,
            zero_division=0
        )

        test_recall_90 = recall_score(
            test_actual,
            predictions_90,
            zero_division=0
        )

    else:

        threshold_90 = None
        test_precision_90 = None
        test_recall_90 = None

    final_results = {

        "Selected_Model": best_model_name,

        "Test_Average_Precision":
            ranking_metrics["Average_Precision"],

        "Test_ROC_AUC":
            ranking_metrics["ROC_AUC"],

        "Bootstrap_CI_Lower": lower_ci,

        "Bootstrap_CI_Upper": upper_ci,

        "Cost_Optimized_Threshold": best_threshold,

        "Test_Precision":
            test_cost["Precision"],

        "Test_Recall":
            test_cost["Recall"],

        "Test_Alerts":
            test_cost["Alerts"],

        "True_Positives":
            test_cost["True_Positives"],

        "False_Positives":
            test_cost["False_Positives"],

        "Missed_Frauds":
            test_cost["Missed_Frauds"],

        "Baseline_Cost":
            test_amounts[test_actual == 1].sum(),

        "Fraud_Amount_Caught":
            test_cost["Fraud_Amount_Caught"],

        "Missed_Fraud_Amount":
            test_cost["Missed_Fraud_Amount"],

        "Review_Cost":
            test_cost["Review_Cost"],

        "Model_Total_Cost":
            test_cost["Total_Cost"],

        "Net_Savings":
            test_cost["Net_Savings"],

        "Validation_90_Precision_Threshold":
            threshold_90,

        "Test_Precision_at_90_Validation_Point":
            test_precision_90,

        "Test_Recall_at_90_Validation_Point":
            test_recall_90
    }

    final_results_df = pd.DataFrame(
        [final_results]
    )

    final_results_df.to_csv(
        REPORT_FOLDER / "final_evaluation.csv",
        index=False
    )

    prediction_df = test_df[
        ["row_number", "Time", "Amount", "Class"]
    ].copy()

    prediction_df["score"] = test_scores

    prediction_df = prediction_df.sort_values(
        by="row_number"
    )

    prediction_df.to_csv(
        PREDICTION_PATH,
        index=False
    )

    joblib.dump(
        final_model,
        MODEL_PATH
    )

    metadata = {

        "model_name": best_model_name,

        "feature_columns": FEATURE_COLUMNS,

        "optimal_threshold": best_threshold,

        "review_cost": REVIEW_COST,

        "duplicate_policy": "Remove exact duplicate rows, keep first occurrence",

        "train_validation_test_split": "60:20:20",

        "random_state": RANDOM_STATE

    }

    if threshold_90 is not None:
        metadata["threshold_for_90_percent_validation_precision"] = float(
            threshold_90
        )

    with open(METADATA_PATH, "w") as file:

        json.dump(
            metadata,
            file,
            indent=4
        )

    print("\n--------------------------------")
    print("FINAL PROJECT RESULTS")
    print("--------------------------------")

    print("Selected Model:", best_model_name)

    print("Test Average Precision:",
          ranking_metrics["Average_Precision"])

    print("Test ROC-AUC:",
          ranking_metrics["ROC_AUC"])

    print("95% Bootstrap CI:", lower_ci, "-", upper_ci)

    print("Optimal Threshold:", best_threshold)

    print("Test Net Savings:", test_cost["Net_Savings"])

    print("\nModel and predictions saved successfully.")


if __name__ == "__main__":
    main()
