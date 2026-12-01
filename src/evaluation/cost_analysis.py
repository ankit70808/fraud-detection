import numpy as np
import pandas as pd

from sklearn.metrics import precision_score, recall_score


def calculate_threshold_metrics(
    y_true,
    scores,
    amounts,
    thresholds,
    review_cost
):

    y_true = np.asarray(y_true)
    scores = np.asarray(scores)
    amounts = np.asarray(amounts)

    if not (len(y_true) == len(scores) == len(amounts)):
        raise ValueError(
            "Labels, scores and amounts must have equal lengths."
        )

    results = []

    baseline_cost = amounts[y_true == 1].sum()

    for threshold in thresholds:

        predictions = (
            scores >= threshold
        ).astype(int)

        tp = (
            (predictions == 1) &
            (y_true == 1)
        ).sum()

        fp = (
            (predictions == 1) &
            (y_true == 0)
        ).sum()

        fn = (
            (predictions == 0) &
            (y_true == 1)
        ).sum()

        alerts = predictions.sum()

        fraud_caught = amounts[
            (predictions == 1) &
            (y_true == 1)
        ].sum()

        missed_amount = amounts[
            (predictions == 0) &
            (y_true == 1)
        ].sum()

        total_review_cost = alerts * review_cost

        total_cost = (
            total_review_cost +
            missed_amount
        )

        net_savings = baseline_cost - total_cost

        precision = precision_score(
            y_true,
            predictions,
            zero_division=0
        )

        recall = recall_score(
            y_true,
            predictions,
            zero_division=0
        )

        results.append({
            "Threshold": threshold,
            "Alerts": alerts,
            "True_Positives": tp,
            "False_Positives": fp,
            "Missed_Frauds": fn,
            "Precision": precision,
            "Recall": recall,
            "Fraud_Amount_Caught": fraud_caught,
            "Missed_Fraud_Amount": missed_amount,
            "Review_Cost": total_review_cost,
            "Total_Cost": total_cost,
            "Net_Savings": net_savings
        })

    return pd.DataFrame(results)


def find_best_threshold(threshold_results):

    if threshold_results.empty:
        raise ValueError(
            "Threshold results are empty."
        )

    best_position = threshold_results[
        "Total_Cost"
    ].idxmin()

    best_result = threshold_results.loc[
        best_position
    ]

    return best_result
