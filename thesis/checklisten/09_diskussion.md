# Checkliste: Kapitel 9 — Diskussion

Arbeitsnotiz — *was* in jedem Abschnitt abgedeckt sein soll. Nicht Teil des LaTeX-Builds.
Hält **T1** (reichere Merkmale) + **T3** (Datenschutz). **T2** (Prävention vs. Detektion) ist
bewusst ausgeschlossen (Abschn. 5.5). Leitspannung: mehr Merkmale ↑ Erkennung, ↓ Datenminimierung.

## 9.1 Einordnung der Ergebnisse und Grenzen

- Brücke aus Kap. 8: Headline kurz, dann ehrlich begrenzen (synthetische Normalklasse, kleine Population, naiver Angreifer).
- rssi_std mit der Zwischenpräsentation versöhnen: dort volles viertes Merkmal, hier als fragil relativiert.
- Ablationsergebnis in **einem** Satz; Konsequenz für die Klasse-A-Merkmale (9.2) ziehen.

## 9.2 Erweiterung der Merkmale entlang der Datenebene

- Gliederung nach **Datenebene** (= Datenschutzkosten), nicht nach Merkmalsanzahl.
- Klasse A (reward-plane-nativ, keine neuen Personendaten, aber Generator-Erweiterung — kein `dispenser_id`):
  Spender-/Stations-Diversität, Burst-Mikrostruktur, Peer-Group-Normierung → robuster Ersatz für rssi_std.
- Klasse B (keine neue Quelle, Kosten in Erklärbarkeit): Sequenz-/Zeitreihenmodelle (LSTM-Autoencoder), als Ausblick.
- Klasse C (neue Quellen, hochwirksam, datenschutzteuer): Dienstplan-Abgleich, Sniffer-Co-Lokation → Brücke zu 9.3.

## 9.3 Datenschutz und Datenminimierung

- Datenminimierung (Art. 5 Abs. 1 lit. c) stärkt die Abwägung, gewinnt sie nicht automatisch.
- Rechtsgrundlage Art. 6 Abs. 1 lit. f + ErwG 47 (zuvor lit. b verwerfen); § 26 BDSG europarechtswidrig.
- Art. 9 Inferenz-Doktrin: grobe Tagesaggregate eher außerhalb, feingranulare Klasse-C-Daten kippen hinein.
- Zweckbindung (lit. b, Art. 6 Abs. 4) als Grenze für T1; Speicherbegrenzung; Pseudonymität (noch nicht implementiert).

## 9.4 Beschäftigtenschutz und Governance

- Mitbestimmung (BetrVG § 87 Abs. 1 Nr. 6); Betriebs-/Dienstvereinbarung (Art. 88 Abs. 2); DSFA-Pflicht (Art. 35).
- Garantien: Aggregation, Pseudonymisierung, Re-Identifikation nur bei Verdacht, Vier-Augen-Prinzip,
  menschliche Prüfung **vor** Konsequenzen (Art. 22; reale FP bei Precision ~0,875).
- **Offen:** Trägerschaft (Capture „Stralsund" vs. Firmware Greifswald) → bis zur Klärung beide Zweige
  (privat: Art. 6 Abs. 1 lit. f + BetrVG; öffentlich: lit. e + LDSG M-V + PersVG M-V).

## Hinweise

- Fallzitate **web-verifiziert**: EuGH C-34/21 (30.03.2023), BAG 8 AZR 209/21 (08.05.2025),
  EuGH C-184/20 (01.08.2022), EuGH C-252/21 (04.07.2023). „hinreichende Gewissheit"-Formel
  fallen gelassen (nicht belegt). Rechtsquellen **inline** zitiert, nicht in `bibliography.bib`.
