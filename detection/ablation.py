"""Ablation study: does the fragile rssi_std feature actually buy detection power?

Compares the full 4-feature Isolation Forest against a 3-feature model that drops
rssi_std (the behavioural features only: count, median_gap, hourly_entropy).

Methodology mirrors model.ipynb exactly (same estimator, contamination sweep,
train/test split, and fraud-class metrics), so the numbers are directly comparable.
As a self-check it first reproduces the known 4-feature headline
(P 0.875 / R 1.000 / F1 0.933 / Acc 0.983; TN 203, FP 4, FN 0, TP 28 at c=0.03).
"""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)

DATA_DIR = Path(__file__).parent / "data"
FIG_DIR = Path(__file__).parent / "figures" / "plots"
FIG_DIR.mkdir(parents=True, exist_ok=True)

RANDOM_STATE = 42
SWEEP = [0.005, 0.01, 0.02, 0.03, 0.04, 0.05, 0.07, 0.10]
FEATURES_4 = ["count", "median_gap", "hourly_entropy", "rssi_std"]
FEATURES_3 = ["count", "median_gap", "hourly_entropy"]

train = pd.read_csv(DATA_DIR / "train_features.csv")
test = pd.read_csv(DATA_DIR / "test_features.csv")
y_true = test["is_fraud"].values


def evaluate(features, contamination):
    """Fit on normal train data, score the mixed test set (same as model.ipynb)."""
    model = IsolationForest(
        n_estimators=100, contamination=contamination, random_state=RANDOM_STATE
    )
    model.fit(train[features].values)
    y_pred = (model.predict(test[features].values) == -1).astype(int)
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
    return {
        "contamination": contamination,
        "precision": precision_score(y_true, y_pred, zero_division=0),
        "recall": recall_score(y_true, y_pred, zero_division=0),
        "f1": f1_score(y_true, y_pred, zero_division=0),
        "accuracy": accuracy_score(y_true, y_pred),
        "TN": int(tn), "FP": int(fp), "FN": int(fn), "TP": int(tp),
    }


def sweep_table(title, features):
    print(f"\n### {title} — {len(features)} features: {', '.join(features)}")
    print(f"{'cont':>6} {'prec':>6} {'rec':>6} {'f1':>6} {'acc':>6} "
          f"{'TN':>4} {'FP':>3} {'FN':>3} {'TP':>3}")
    rows = []
    for c in SWEEP:
        r = evaluate(features, c)
        rows.append(r)
        print(f"{c:6.3f} {r['precision']:6.3f} {r['recall']:6.3f} {r['f1']:6.3f} "
              f"{r['accuracy']:6.3f} {r['TN']:4d} {r['FP']:3d} {r['FN']:3d} {r['TP']:3d}")
    return rows


print(f"Test set: {len(test)} badge-days, {int(y_true.sum())} fraud "
      f"({y_true.mean():.1%} contamination)")

rows_4 = sweep_table("4-feature (full model — self-check)", FEATURES_4)
rows_3 = sweep_table("3-feature (ablation: rssi_std removed)", FEATURES_3)

print("\n### Headline comparison at contamination = 0.03")
for name, feats in [("4-feature", FEATURES_4), ("3-feature", FEATURES_3)]:
    h = evaluate(feats, 0.03)
    print(f"  {name}: P={h['precision']:.3f}  R={h['recall']:.3f}  F1={h['f1']:.3f}  "
          f"Acc={h['accuracy']:.3f}  (TN {h['TN']}, FP {h['FP']}, FN {h['FN']}, TP {h['TP']})")

# Comparison figure (F1 vs contamination, 3 vs 4 features)
fig, ax = plt.subplots(figsize=(7, 4))
xs = [r["contamination"] for r in rows_4]
ax.plot(xs, [r["f1"] for r in rows_4], "o-", label="F1 (4 Merkmale)")
ax.plot(xs, [r["f1"] for r in rows_3], "s--", label="F1 (3 Merkmale, ohne rssi_std)")
ax.axvline(0.03, color="k", linestyle=":", linewidth=1, label="gewählt = 0,03")
ax.set_xlabel("Kontamination")
ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}".replace(".", ",")))
ax.set_ylabel("F1-Maß")
ax.set_ylim(0, 1.02)
ax.legend()
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(FIG_DIR / "ablation_3v4.png", dpi=150)
print(f"\nSaved figure: {FIG_DIR / 'ablation_3v4.png'}")
