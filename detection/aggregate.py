"""Aggregate raw sanitisation events into per-badge-per-day features.

For each (device_id, calendar_date) pair, computes the three features used by
the Isolation Forest:
  - count: number of events that day
  - median_gap: median seconds between consecutive events
  - hourly_entropy: Shannon entropy (base 2) of event distribution across 24 hours

Badge-days with fewer than 2 events are dropped (median gap undefined).

Reads:
  - train_normal.csv -> writes train_features.csv
  - test_mixed.csv   -> writes test_features.csv (with is_fraud label from fraud_ids.txt)
"""

import csv
import math
import statistics
from collections import defaultdict
from datetime import datetime
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data"
MIN_EVENTS_PER_DAY = 2


def shannon_entropy(counts):
    total = sum(counts)
    if total == 0:
        return 0.0
    return -sum((c / total) * math.log2(c / total) for c in counts if c > 0) + 0.0


def aggregate(input_path, output_path, fraud_ids=None):
    fraud_set = set(fraud_ids or [])

    groups = defaultdict(list)  # (device_id, date) -> [(timestamp, hour, rssi)]
    with open(input_path) as f:
        for row in csv.DictReader(f):
            ts = int(row["timestamp"])
            dt = datetime.fromisoformat(row["datetime_MESZ"])
            rssi = int(row["rssi"])
            groups[(row["device_id"], dt.strftime("%Y-%m-%d"))].append((ts, dt.hour, rssi))

    rows = []
    dropped = 0
    for (device_id, date), evts in sorted(groups.items()):
        if len(evts) < MIN_EVENTS_PER_DAY:
            dropped += 1
            continue

        evts.sort(key=lambda e: e[0])
        timestamps = [e[0] for e in evts]
        hours = [e[1] for e in evts]
        rssi_values = [e[2] for e in evts]

        gaps = [timestamps[i] - timestamps[i - 1] for i in range(1, len(timestamps))]

        hour_counts = [0] * 24
        for h in hours:
            hour_counts[h] += 1

        row = {
            "device_id": device_id,
            "date": date,
            "count": len(timestamps),
            "median_gap": int(statistics.median(gaps)),
            "hourly_entropy": round(shannon_entropy(hour_counts), 4),
            "rssi_std": round(statistics.stdev(rssi_values), 4),
        }
        if fraud_set:
            row["is_fraud"] = int(device_id in fraud_set)
        rows.append(row)

    fieldnames = ["device_id", "date", "count", "median_gap", "hourly_entropy", "rssi_std"]
    if fraud_set:
        fieldnames.append("is_fraud")

    with open(output_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    return rows, dropped


def main():
    train_rows, train_dropped = aggregate(
        DATA_DIR / "train_normal.csv", DATA_DIR / "train_features.csv"
    )
    print(f"train_features.csv: {len(train_rows)} badge-days ({train_dropped} dropped)")

    fraud_ids_path = DATA_DIR / "fraud_ids.txt"
    fraud_ids = fraud_ids_path.read_text().strip().split("\n") if fraud_ids_path.exists() else []
    test_rows, test_dropped = aggregate(
        DATA_DIR / "test_mixed.csv", DATA_DIR / "test_features.csv", fraud_ids
    )
    n_fraud = sum(r["is_fraud"] for r in test_rows)
    print(
        f"test_features.csv: {len(test_rows)} badge-days "
        f"({len(test_rows) - n_fraud} normal, {n_fraud} fraud, "
        f"{n_fraud / len(test_rows):.1%} contamination, {test_dropped} dropped)"
    )


if __name__ == "__main__":
    main()
