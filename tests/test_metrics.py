import pytest

from src.evaluation.metrics import calculate_ranking_metrics

from src.evaluation.cost_analysis import (
    calculate_threshold_metrics,
    find_best_threshold
)


def test_ranking_metrics():

    y_true = [0, 0, 1, 1]

    scores = [0.1, 0.2, 0.8, 0.9]

    result = calculate_ranking_metrics(
        y_true,
        scores
    )

    assert result["Average_Precision"] == 1.0

    assert result["ROC_AUC"] == 1.0


def test_threshold_calculation():

    y_true = [1, 0, 1, 0]

    scores = [0.9, 0.8, 0.4, 0.1]

    amounts = [100, 20, 50, 30]

    thresholds = [0.5]

    review_cost = 5

    results = calculate_threshold_metrics(
        y_true,
        scores,
        amounts,
        thresholds,
        review_cost
    )

    result = results.iloc[0]

    assert result["Alerts"] == 2

    assert result["True_Positives"] == 1

    assert result["False_Positives"] == 1

    assert result["Missed_Frauds"] == 1

    assert result["Fraud_Amount_Caught"] == 100

    assert result["Missed_Fraud_Amount"] == 50

    assert result["Review_Cost"] == 10

    assert result["Total_Cost"] == 60

    assert result["Net_Savings"] == 90


def test_best_threshold():

    y_true = [1, 0, 1, 0]

    scores = [0.9, 0.8, 0.4, 0.1]

    amounts = [100, 20, 50, 30]

    thresholds = [0.3, 0.5, 0.7, 0.9]

    results = calculate_threshold_metrics(
        y_true,
        scores,
        amounts,
        thresholds,
        review_cost=5
    )

    best_result = find_best_threshold(results)

    assert best_result["Total_Cost"] == results["Total_Cost"].min()
