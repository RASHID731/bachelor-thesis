"""Baseline comparison: Isolation Forest vs. One-Class SVM, Local Outlier Factor,
and a simple count-threshold rule.

Same data, split, features and fraud-class metrics as model.ipynb / ablation.py.
Distance-based methods (OC-SVM, LOF) are given standardised features (scaler fit on
the normal training data); the Isolation Forest is scale-invariant and uses the raw
features. The Isolation Forest row reproduces the known headline as a self-check.
"""

from pathlib import Path

import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.neighbors import LocalOutlierFactor
from sklearn.svm import OneClassSVM
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (
    accuracy_score, confusion_matrix, f1_score, precision_score, recall_score,
)

DATA_DIR = Path(__file__).parent / "data"
FEATURES = ["count", "median_gap", "hourly_entropy", "rssi_std"]
RANDOM_STATE = 42
NU = 0.03  # ~ expected outlier fraction, comparable to the Isolation Forest's contamination

train = pd.read_csv(DATA_DIR / "train_features.csv")
test = pd.read_csv(DATA_DIR / "test_features.csv")
y = test["is_fraud"].values

X_tr = train[FEATURES].values
X_te = test[FEATURES].values

scaler = StandardScaler().fit(X_tr)
X_tr_s = scaler.transform(X_tr)
X_te_s = scaler.transform(X_te)


def metrics(name, y_pred):
    tn, fp, fn, tp = confusion_matrix(y, y_pred, labels=[0, 1]).ravel()
    return {
        "method": name,
        "precision": precision_score(y, y_pred, zero_division=0),
        "recall": recall_score(y, y_pred, zero_division=0),
        "f1": f1_score(y, y_pred, zero_division=0),
        "accuracy": accuracy_score(y, y_pred),
        "FP": int(fp), "FN": int(fn),
    }


rows = []

# Isolation Forest (reference / self-check) — raw features, scale-invariant
m = IsolationForest(n_estimators=100, contamination=0.03, random_state=RANDOM_STATE).fit(X_tr)
rows.append(metrics("Isolation Forest (c=0.03)", (m.predict(X_te) == -1).astype(int)))

# One-Class SVM — standardised features
m = OneClassSVM(nu=NU, gamma="scale").fit(X_tr_s)
rows.append(metrics(f"One-Class SVM (nu={NU})", (m.predict(X_te_s) == -1).astype(int)))

# Local Outlier Factor (novelty) — standardised features
m = LocalOutlierFactor(novelty=True, contamination=NU).fit(X_tr_s)
rows.append(metrics(f"LOF (novelty, c={NU})", (m.predict(X_te_s) == -1).astype(int)))

# Simple threshold rule on the event count
THR = 30
rows.append(metrics(f"Schwellenwert count > {THR}", (test["count"].values > THR).astype(int)))

df = pd.DataFrame(rows)
print(f"Test: {len(test)} badge-days, {int(y.sum())} fraud ({y.mean():.1%})\n")
print(df.to_string(index=False,
      formatters={"precision": "{:.3f}".format, "recall": "{:.3f}".format,
                  "f1": "{:.3f}".format, "accuracy": "{:.3f}".format}))
print(f"\nNote: normal count max = {train['count'].max()}, "
      f"fraud count min = {test[test.is_fraud==1]['count'].min()} "
      f"-> a single count threshold separates this synthetic data perfectly.")
