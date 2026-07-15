"""Generate synthetic hand-sanitisation event data for fraud detection.

Produces two files in this directory:
- train_normal.csv: only normal nurses, used to fit the Isolation Forest.
- test_mixed.csv: normal nurses + fraud badges, used to measure precision/recall.

Schema matches the existing simulated_*.csv files: timestamp,datetime_MESZ,device_id.
"""

import csv
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data"
SEED = 42

N_NURSES = 20
N_FRAUD = 2
TRAIN_DAYS = 30
TEST_DAYS = 14
TRAIN_START = datetime(2026, 4, 1, tzinfo=timezone.utc)
TEST_START = datetime(2026, 5, 1, tzinfo=timezone.utc)

# (start_hour, duration_hours)
SHIFTS = {
    "morning": (6, 8),
    "afternoon": (14, 8),
    "night": (22, 8),
}
WORK_DAYS_PER_WEEK = 5

NORMAL_EVENTS_PER_SHIFT = (5, 20)
NORMAL_MIN_GAP_S = 30

FRAUD_EVENTS_PER_DAY = (50, 200)
FRAUD_MIN_GAP_S = 5

# RSSI in dBm — calibrated from the Stralsund BLE capture (events_raw.csv):
#   - Per-badge mean: median -74 dBm, cross-badge std 4 dBm
#   - Per-badge std (within session): median 4.2 dBm
# Each badge gets its own baseline (typical distance), and per-event RSSI jitters
# around it. Fraud scripts run from a fixed location, so within-day std is much
# tighter (assumed ~1.5 dBm — close to the BLE thermal noise floor).
RSSI_BASELINE_MEAN = -74
RSSI_BASELINE_STD = 4
NORMAL_RSSI_STD = 4.2
FRAUD_RSSI_STD = 1.5
RSSI_MIN = -95
RSSI_MAX = -30


def sample_rssi(rng, baseline, std):
    return max(RSSI_MIN, min(RSSI_MAX, round(rng.gauss(baseline, std))))


def generate_device_id(rng):
    return "".join(rng.choice("0123456789abcdef") for _ in range(16))


def enforce_min_gap(offsets, min_gap):
    offsets.sort()
    for i in range(1, len(offsets)):
        if offsets[i] - offsets[i - 1] < min_gap:
            offsets[i] = offsets[i - 1] + min_gap
    return offsets


def generate_normal_events(badge_id, shift, baseline, start_date, n_days, rng):
    events = []
    shift_start_h, duration_h = SHIFTS[shift]
    duration_s = duration_h * 3600

    for day_offset in range(n_days):
        if rng.random() > WORK_DAYS_PER_WEEK / 7:
            continue

        date = start_date + timedelta(days=day_offset)
        shift_start = date.replace(hour=shift_start_h, minute=0, second=0, microsecond=0)
        n_events = rng.randint(*NORMAL_EVENTS_PER_SHIFT)

        offsets = [rng.uniform(0, duration_s) for _ in range(n_events)]
        offsets = enforce_min_gap(offsets, NORMAL_MIN_GAP_S)

        for offset in offsets:
            ts = shift_start + timedelta(seconds=int(offset))
            rssi = sample_rssi(rng, baseline, NORMAL_RSSI_STD)
            events.append((int(ts.timestamp()), ts, badge_id, rssi))

    return events


def generate_fraud_events(badge_id, baseline, start_date, n_days, rng):
    events = []
    for day_offset in range(n_days):
        date = start_date + timedelta(days=day_offset)
        n_events = rng.randint(*FRAUD_EVENTS_PER_DAY)

        offsets = [rng.uniform(0, 86400) for _ in range(n_events)]
        offsets = enforce_min_gap(offsets, FRAUD_MIN_GAP_S)

        for offset in offsets:
            ts = date + timedelta(seconds=int(offset))
            rssi = sample_rssi(rng, baseline, FRAUD_RSSI_STD)
            events.append((int(ts.timestamp()), ts, badge_id, rssi))

    return events


def write_csv(events, path):
    events.sort(key=lambda e: e[0])
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["timestamp", "datetime_MESZ", "device_id", "rssi"])
        for ts, dt, did, rssi in events:
            w.writerow([ts, dt.strftime("%Y-%m-%d %H:%M:%S+00:00"), did, rssi])


def main():
    rng = random.Random(SEED)

    # Distribute nurses across shifts: 8 morning, 8 afternoon, 4 night.
    # Each nurse also gets a baseline RSSI (their typical distance from a dispenser).
    shift_pool = ["morning"] * 8 + ["afternoon"] * 8 + ["night"] * 4
    rng.shuffle(shift_pool)
    nurses = [
        (generate_device_id(rng), shift_pool[i], rng.gauss(RSSI_BASELINE_MEAN, RSSI_BASELINE_STD))
        for i in range(N_NURSES)
    ]

    # Training: normal only
    train_events = []
    for badge_id, shift, baseline in nurses:
        train_events.extend(
            generate_normal_events(badge_id, shift, baseline, TRAIN_START, TRAIN_DAYS, rng)
        )
    write_csv(train_events, DATA_DIR / "train_normal.csv")

    n_train_badges = len({e[2] for e in train_events})
    print(f"train_normal.csv: {len(train_events)} events, {n_train_badges} badges")

    # Test: normal + fraud
    test_events = []
    for badge_id, shift, baseline in nurses:
        test_events.extend(
            generate_normal_events(badge_id, shift, baseline, TEST_START, TEST_DAYS, rng)
        )

    fraud_ids = [generate_device_id(rng) for _ in range(N_FRAUD)]
    for fraud_id in fraud_ids:
        baseline = rng.gauss(RSSI_BASELINE_MEAN, RSSI_BASELINE_STD)
        test_events.extend(generate_fraud_events(fraud_id, baseline, TEST_START, TEST_DAYS, rng))

    write_csv(test_events, DATA_DIR / "test_mixed.csv")
    (DATA_DIR / "fraud_ids.txt").write_text("\n".join(fraud_ids) + "\n")

    fraud_set = set(fraud_ids)
    n_fraud_evts = sum(1 for e in test_events if e[2] in fraud_set)
    n_normal_evts = len(test_events) - n_fraud_evts
    print(
        f"test_mixed.csv: {len(test_events)} events "
        f"({n_normal_evts} normal, {n_fraud_evts} fraud), "
        f"{len({e[2] for e in test_events})} badges"
    )
    print(f"Fraud badge IDs: {fraud_ids}")


if __name__ == "__main__":
    main()
