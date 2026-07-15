# Checkliste: Kapitel 7 — Methodik und Implementierung

Arbeitsnotiz — *was* in jedem Abschnitt abgedeckt sein soll. Nicht Teil des LaTeX-Builds.
Bewusst **zusammengelegt** (nicht zurücksplitten). Engineering lebt hier; Merkmals-Semantik in
Kap. 6, Ergebnis-KPIs in Kap. 8.

## 7.1 Lösungsraum: Verfahren zur Anomalieerkennung

- Rahmen: unüberwacht (keine Labels, Verweis Abschn. 2.3).
- Kandidaten mit Prinzip: Isolation Forest, One-Class SVM, Local Outlier Factor, Schwellenwert-Baseline.
- Kriterien: kein Label nötig, Eignung bei wenigen Merkmalen, Interpretierbarkeit, Robustheit, Aufwand.

## 7.2 Auswahl: Isolation Forest

- Begründung gegenüber 7.1: unüberwacht, gut auf niedrigdimensionalen Merkmalen, effizient/interpretierbar.
- Trainings-Setup: Fit **nur** auf Normaldaten; zeitlicher Split (April → Mai).
- Scoring: `predict()==-1` → Fraud; `anomaly_score = -decision_function`.
- `contamination` als Stellschraube (Hospital 0,01–0,05), getrennt von der Test-Kontamination.

## 7.3 Implementierung der Pipeline

- Überblick (Generieren → Aggregieren → Modell); Reproduzierbarkeit (keine Versions-Pins,
  Zeitzonen-Hinweis, durchgängig `SEED/random_state=42`). Listings → Anhang A.5.

### 7.3.1 Datengenerierung (generate_synthetic.py)

- Umsetzung des Angreiferprofils aus Abschn. 4.2 als Code; `enforce_min_gap()`; RSSI-Kalibrierung.
- Ausgabeschema + Split `train_normal.csv` / `test_mixed.csv`. **Keine** Profilwert-Doppelung, nur `\ref`.

### 7.3.2 Merkmalsaggregation (aggregate.py)

- Verdichtung zu einer Zeile je (Badge, Tag): `shannon_entropy()`, Gap-Median, `rssi_std`, Drop-Regel.
- **Nur** die Berechnung — Semantik/Wertebereiche stehen in Abschn. 6.3.

### 7.3.3 Modelltraining und Scoring (model.ipynb)

- sklearn `IsolationForest(n_estimators=100, contamination=0.03, random_state=42)`; Fit nur Normaldaten.
- Übergang: Ergebnisse, KPIs, Sweep und Ablation → Kap. 8 (kein Ergebniswert hier außer dem Setup-Fakt).

## Hinweise

- **Limitation benennen:** `contamination` wurde am Testset getunt (Data Leakage).
- Baseline-Vergleich (OC-SVM/LOF/Schwelle) **implementiert** (`detection/baseline.py`); 7.1 verweist
  jetzt auf die Evaluation (§8.6) statt auf „Future Work".
