# Checkliste: Kapitel 6 — Datengrundlage

Arbeitsnotiz — *was* in jedem Abschnitt abgedeckt sein soll. Nicht Teil des LaTeX-Builds.
Was pro Ereignis beobachtbar ist, warum synthetisch, wie aggregiert wird, die vier Merkmale,
die Cloud-vs-Sniffer-Annahme. Merkmals-**Definitionen** leben hier; Kap. 7 verweist.

## 6.1 Reale Erfassung und RSSI-Kalibrierung

- Capture-Pipeline: `pcapng` → tshark → `events_raw.csv` → Dedup.
- Die Aufnahme kalibriert **nur** die RSSI-Konstanten und geht **nie** ins Modell.
- Ehrliche Validitätsgrenze: nur RSSI empirisch, count/median_gap/hourly_entropy der Normalklasse angenommen.

## 6.2 Synthetische Daten und Aggregation je Badge und Tag

- Warum synthetisch (keine bestätigten Fälle; Datenknappheit, Verweis Kap. 3).
- `generate_synthetic.py`-Schema (`device_id` = Badge, **kein** `dispenser_id`).
- `aggregate.py`: eine Zeile je (Badge, Tag), Drop-Regel `MIN_EVENTS_PER_DAY`.
- Datenminimierung als erste technische Stärke → Brücke zu Abschn. 9.3.

## 6.3 Die vier Merkmale

- Vorspann; Formeln → Anhang A.2, Tabellen-Auszug → Anhang A.3; Separierbarkeit via `feature_space.png`.

### 6.3.1 Die drei verhaltensbasierten Merkmale

- `count`, `median_gap`, `hourly_entropy` mit Normal-vs-Fraud-Wertebereichen.
- Alle drei aus dem Cloud-Buchungsstrom ableitbar (vgl. Abschn. 6.4).

### 6.3.2 rssi_std als fragiles viertes Merkmal

- Echtes viertes Merkmal im Code, aber fragil: (a) sniffer-abhängig (Cloud-Record trägt kein RSSI),
  (b) Kalibrierungslücke (`NORMAL_RSSI_STD=4,2` vs. empirisch ~3,46–4,0).
- Motiviert die Ablation (Abschn. 8.5) und den Ersatz durch reward-plane-native Merkmale (Abschn. 9.2).

## 6.4 Datenebene: Cloud gegen Sniffer

- Spannung **einmal** auflösen: belohnungsrelevante Zählung cloud-seitig (ohne RSSI) vs. Detektor mit
  rssi_std, der einen Sniffer-Feed voraussetzt — Arbeitsannahme explizit machen.
- Drei Merkmale cloud-ableitbar, nur rssi_std braucht den Sniffer; `dispenser_id` im Cloud-Record,
  aber nicht im Detektor → setzt Klasse A in Kap. 9 auf.

## Hinweise

- **Zahl prüfen:** −74 dBm ist die Generator-Konstante, gemessener Median ~−71 dBm, per-Badge-Std ~3,46–3,70.
