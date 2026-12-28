import numpy as np

from src.evaluation.metrics import recall_at_precision
from src.evaluation.metrics import bootstrap_ap_ci


def test_recall_at_precision_found():
    # both frauds have the highest scores, so precision 1 is possible at recall 1
    y_true = np.array([1, 1, 0, 0])
    scores = np.array([0.9, 0.8, 0.7, 0.1])

    assert recall_at_precision(y_true, scores, 0.90) == 1.0


def test_recall_at_precision_not_possible():
    # the only fraud has the lowest score, precision 0.9 is never reached
    y_true = np.array([0, 0, 1])
    scores = np.array([0.9, 0.8, 0.1])

    assert recall_at_precision(y_true, scores, 0.90) == 0


def test_bootstrap_interval():
    y_true = np.array([1, 1, 1, 0, 0, 0, 0, 0, 0, 0] * 10)
    scores = np.array([0.9, 0.8, 0.7, 0.3, 0.2, 0.1, 0.1, 0.2, 0.3, 0.1] * 10)

    ci_low, ci_high = bootstrap_ap_ci(y_true, scores, 200, 42)

    assert ci_low <= ci_high
    assert ci_high <= 1.0