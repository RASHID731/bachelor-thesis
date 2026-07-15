# Checkliste: Kapitel 8 — Evaluation

Arbeitsnotiz — *was* in jedem Abschnitt abgedeckt sein soll. Nicht Teil des LaTeX-Builds.
Ergebnisse leben **hier**; Interpretation/Konsequenzen in Kap. 9.

## 8.1 Evaluationsaufbau und Versuchsdesign

- 20 normale + 2 Fraud-Badges (Profil aus Kap. 4/5, nur verweisen).
- Zeitlicher Split: 30 Tage April (460 Badge-Tage, normal-only) → 14 Tage Mai (235 Badge-Tage).
- 28 Fraud-Badge-Tage = 11,9 % Test-Kontamination; `SEED/random_state=42`.
- **Explizit:** 11,9 % ist der Testanteil, **nicht** die Hospital-Prior.

## 8.2 Bewertungsmaße (KPIs)

- Precision, Recall, F1, Accuracy, Confusion-Matrix (TP/FP/FN/TN) — vor der Meldung definieren.
- Asymmetrische Kosten: FN belohnt Betrug, FP verdächtigt Ehrliche (löst Prüfung, Abschn. 9.4, aus).
- Haltung „Recall vor Precision". Nur Definition — Zahlen in 8.3.

## 8.3 Erkennungsleistung des Vier-Merkmal-Modells

- Headline @ `contamination=0,03`: Precision 0,875, Recall 1,000, F1 0,933, Accuracy 0,983.
- Confusion: TN=203, FP=4, FN=0, TP=28. Plots `score_distribution.png`, `feature_space.png` (zeigt nur 3 von 4).
- Ergebnis-Plots direkt im Haupttext (Duplikat-Anhang A.6 bewusst entfallen).

## 8.4 Sensitivität gegenüber dem Kontaminationsparameter

- Sweep 0,005–0,10 als Tabelle; 0,03 als best-F1/Knie begründen; Trade-off im Klinikkontext.
- `contamination_sweep.png`.
- **Ehrlich und substanziell hier:** `contamination` am Testset getunt (Data Leakage); in 8.8 nur listen.

## 8.5 Ablation: Drei gegen vier Merkmale

- Isolation Forest **ohne** `rssi_std` refitten, Sweep erneut, 3- vs. 4-Merkmal-KPIs nebeneinander.
- Argument: kauft das fragile rssi_std echte Erkennungskraft, oder trennen die drei robusten Merkmale bereits?
- Speist das T1-„rssi_std ersetzen"-Argument (Abschn. 9.2).

## 8.6 Vergleich mit weiteren Verfahren

- IF gegen One-Class SVM, LOF und Schwellenwertregel (`count>30`) bei vergleichbarem Betriebspunkt;
  abstandsbasierte Verfahren (OC-SVM/LOF) zuvor standardisiert.
- Ergebnis: IF bestes Anomalieverfahren (F1 0,933 vs. LOF 0,918, OC-SVM 0,824); `count>30` trennt perfekt
  → Hinweis auf leichte Trennbarkeit der synthetischen Daten (→ 8.8). `detection/baseline.py`.

## 8.7 Robustheit gegenüber einem informierten Angreifer

- Einzel-Merkmal-Evasion vs. der **gemeinsame** Constraint; 31-s-Grenze (Abschn. 5.3) deckelt Durchsatz.
- Ehrliche Grenze: nur **ein** naives Fraud-Profil getestet → Future Work (Abschn. 10.3).
- Abgrenzung zu Abschn. 4.3: hier, ob der **Detektor** den informierten Angreifer überlebt.

## 8.8 Grenzen der Evaluation

- Leakage; nur RSSI empirisch kalibriert; kleines Fraud-N (2 Badges/28 Badge-Tage); ein Angreiferprofil;
  rssi_std-Konstante 4,2; leichte Trennbarkeit der synthetischen Daten (`count>30` trennt perfekt, → 8.6).

## Hinweise

- Ablation (8.5, `ablation.py`) und Baseline (8.6, `baseline.py`) **implementiert**: 3-Merkmal F1 0,885 vs.
  4-Merkmal 0,933; IF bestes Anomalieverfahren (LOF 0,918, OC-SVM 0,824), Schwellenwert `count>30` trennt
  perfekt → synthetische Daten leicht trennbar (ehrliche Grenze, in 8.8 benannt). Figur `ablation_3v4.png`.
- Mit n=28 Fraud-Tagen Punktschätzer nicht überinterpretieren (zweite Nachkommastelle).
