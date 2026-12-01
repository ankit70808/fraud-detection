import numpy as np

from sklearn.metrics import (
    average_precision_score,
    roc_auc_score,
    precision_recall_curve
)


def calculate_ranking_metrics(y_true, scores):

    ap = average_precision_score(
        y_true,
        scores
    )

    roc = roc_auc_score(
        y_true,
        scores
    )

    return {
        "Average_Precision": ap,
        "ROC_AUC": roc
    }


def bootstrap_ap_ci(
    y_true,
    scores,
    n_iterations=1000,
    random_state=42
):

    y_true = np.array(y_true)
    scores = np.array(scores)

    rng = np.random.default_rng(random_state)

    ap_values = []

    for i in range(n_iterations):

        sample_indices = rng.choice(
            len(y_true),
            size=len(y_true),
            replace=True
        )

        sample_y = y_true[sample_indices]
        sample_scores = scores[sample_indices]

        if len(np.unique(sample_y)) < 2:
            continue

        ap = average_precision_score(
            sample_y,
            sample_scores
        )

        ap_values.append(ap)

    if len(ap_values) == 0:
        raise ValueError(
            "Bootstrap failed. No valid samples found."
        )

    lower_limit = np.percentile(
        ap_values,
        2.5
    )

    upper_limit = np.percentile(
        ap_values,
        97.5
    )

    return lower_limit, upper_limit


def recall_at_min_precision(
    y_true,
    scores,
    min_precision=0.90
):

    precision, recall, thresholds = precision_recall_curve(
        y_true,
        scores
    )

    valid_positions = np.where(
        precision[:-1] >= min_precision
    )[0]

    if len(valid_positions) == 0:
        return None

    best_position = valid_positions[
        np.argmax(recall[:-1][valid_positions])
    ]

    return {
        "Threshold": thresholds[best_position],
        "Precision": precision[best_position],
        "Recall": recall[best_position]
    }
