# Checkliste: Kapitel 10 — Fazit und Ausblick

Arbeitsnotiz — *was* in jedem Abschnitt abgedeckt sein soll. Nicht Teil des LaTeX-Builds.
Schlank, **keine** neuen Behauptungen/Zitate; keine T2-Wiederholung (nur Verweis Abschn. 5.5),
keine Rechtsherleitung (die ist in Kap. 9). Keine Kennzahl, die nicht schon stromaufwärts stand.

## 10.1 Zusammenfassung und Beantwortung der Forschungsfrage

- Ergebniskette: Angriff real und auf Protokollebene nicht präventiv lösbar (Verweis Abschn. 5.5)
  → verhaltensbasierte Detektion als notwendiger, komplementärer Schutz.
- Forschungsfrage aus Abschn. 1.3 beantworten: Einzelereignis nicht prüfbar, Betrug nur im Muster.
- Beitrag: (1) Angriffsprototyp, (2) Detektor als Hauptbeitrag.

## 10.2 Ergebnisse und Grenzen

- Headline-KPIs aus Kap. 8 **einmal** (4-Merkmal, 0,03): Recall 1,000, Precision 0,875, F1 0,933, Accuracy 0,983.
- Grenzen kurz bündeln (synthetische Normalklasse, kleine/naive Angreiferpopulation, fragiles rssi_std, Leakage).
- **Keine** neuen Limitationen, keine Tabellen/Abbildungen.

## 10.3 Ausblick

- Sofort: reward-plane-native Klasse-A-Merkmale als robuster rssi_std-Ersatz (Verweis Abschn. 9.2).
- Längerfristig: Sequenz-/Zeitreihenmodelle (LSTM-Autoencoder, Klasse B).
- Validierung an realen statt synthetischen Daten.
- Einsatzvoraussetzungen nur benennen (Betriebs-/Dienstvereinbarung, DSFA, Pseudonymisierung).
- Schlusssatz: Prävention + Detektion als Defense in Depth.
