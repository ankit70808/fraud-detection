import numpy as np

from sklearn.metrics import average_precision_score
from sklearn.metrics import precision_recall_curve


def recall_at_precision(y_true, scores, min_precision):
    precision, recall, thresholds = precision_recall_curve(y_true, scores)

    # precision and recall have one extra value at the end, so it is removed
    precision = precision[:-1]
    recall = recall[:-1]

    good_points = precision >= min_precision

    if good_points.sum() > 0:
        return recall[good_points].max()
    else:
        return 0


def bootstrap_ap_ci(y_true, scores, n_bootstrap, random_state):
    # test rows are picked again and again with replacement and AP is calculated each time
    y_true = np.asarray(y_true)
    scores = np.asarray(scores)

    rng = np.random.RandomState(random_state)
    n_rows = len(y_true)
    ap_list = []

    for i in range(n_bootstrap):
        index = rng.randint(0, n_rows, n_rows)

        # a sample without any fraud cannot give AP
        if y_true[index].sum() == 0:
            continue

        ap_list.append(average_precision_score(y_true[index], scores[index]))

    ci_low = np.percentile(ap_list, 2.5)
    ci_high = np.percentile(ap_list, 97.5)

    return ci_low, ci_high