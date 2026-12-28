import numpy as np

from src.evaluation.cost_analysis import cost_table
from src.evaluation.cost_analysis import choose_threshold


def test_cost_table_values():
    y_true = np.array([1, 0, 1, 0])
    scores = np.array([0.9, 0.8, 0.2, 0.1])
    amounts = np.array([100, 10, 50, 5])

    table = cost_table(y_true, scores, amounts, [0.5], 5)
    row = table.iloc[0]

    # alerts are the first two transactions: 1 fraud caught, 1 false alert, 1 fraud missed
    assert row["Alerts"] == 2
    assert row["TP"] == 1
    assert row["FP"] == 1
    assert row["FN"] == 1

    # total cost = 2 alerts x 5 + missed fraud amount 50 = 60
    assert row["Total_Cost"] == 60

    # loss with no model = 100 + 50 = 150, so money saved = 150 - 60 = 90
    assert row["Net_Savings"] == 90


def test_choose_threshold():
    y_true = np.array([1, 0, 1, 0])
    scores = np.array([0.9, 0.8, 0.2, 0.1])
    amounts = np.array([100, 10, 50, 5])

    table = cost_table(y_true, scores, amounts, [0.15, 0.5, 0.95], 5)

    # at 0.15 three alerts cost 15 and no fraud is missed, which is the cheapest
    assert choose_threshold(table) == 0.15


def test_no_alerts_means_no_model_loss():
    y_true = np.array([1, 0, 1, 0])
    scores = np.array([0.9, 0.8, 0.2, 0.1])
    amounts = np.array([100, 10, 50, 5])

    table = cost_table(y_true, scores, amounts, [0.99], 5)

    assert table.iloc[0]["Alerts"] == 0
    assert table.iloc[0]["Net_Savings"] == 0