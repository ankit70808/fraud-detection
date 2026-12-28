import numpy as np
import pandas as pd


def cost_table(y_true, scores, amounts, thresholds, cost_per_alert):
    y_true = np.asarray(y_true)
    scores = np.asarray(scores)
    amounts = np.asarray(amounts)

    rows = []

    # loss if there is no model, every fraud is missed
    no_model_loss = amounts[y_true == 1].sum()

    for t in thresholds:
        alert = scores >= t

        tp = (alert & (y_true == 1)).sum()
        fp = (alert & (y_true == 0)).sum()
        fn = ((~alert) & (y_true == 1)).sum()
        tn = ((~alert) & (y_true == 0)).sum()

        alerts = alert.sum()
        fraud_caught = amounts[alert & (y_true == 1)].sum()
        missed_amount = amounts[(~alert) & (y_true == 1)].sum()

        total_cost = alerts * cost_per_alert + missed_amount
        net_savings = no_model_loss - total_cost

        if alerts > 0:
            precision = tp / alerts
        else:
            precision = 0

        if (tp + fn) > 0:
            recall = tp / (tp + fn)
        else:
            recall = 0

        rows.append({
            "Threshold": t,
            "Alerts": alerts,
            "TP": tp,
            "FP": fp,
            "FN": fn,
            "TN": tn,
            "Precision": precision,
            "Recall": recall,
            "Fraud_Caught": fraud_caught,
            "Missed_Amount": missed_amount,
            "Total_Cost": total_cost,
            "Net_Savings": net_savings
        })

    return pd.DataFrame(rows)


def choose_threshold(cost_df):
    # threshold with the minimum total cost
    best_index = cost_df["Total_Cost"].idxmin()
    return cost_df.loc[best_index, "Threshold"]