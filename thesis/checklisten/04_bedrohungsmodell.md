# Checkliste: Kapitel 4 — Bedrohungsmodell

Arbeitsnotiz — *was* in jedem Abschnitt abgedeckt sein soll. Nicht Teil des LaTeX-Builds.
Definiert systematisch: wer greift an, womit, gegen welche Werte, über welche Schwäche, wie
wahrscheinlich. Das Argument Prävention vs. Detektion gehört **nicht** hierher (Abschn. 5.5).

## 4.1 BLE-Sicherheit und die Kernschwachstelle

- Vorspann: Assets (Integrität der gezählten Ereignisse + Belohnung) und Insider mit legitimem Badge.
- Schutzmenü: Pairing/Bonding, Security Mode 1 Level 2/3/4, LE Secure Connections, Just Works
  (kein MITM-Schutz), GATT Signed Writes/CSRK.
- Kernbefund: Buchungs-Write-Charakteristik 0xBEEF in `SET_OPEN` — jeder Central darf schreiben.
- Konzeptionell; Firmware-Beleg → Abschn. 5.1; deskriptive Grundlagen → Kap. 2.

## 4.2 Angreifermodell und Annahmen

- Fähigkeiten: BLE-Central in Funkreichweite (Laptop), keine Schlüssel nötig, kein physischer Eingriff.
- Insider-Charakter (Auth sperrt ihn nicht aus — nur benennen, nicht ausargumentieren).
- **Unverifizierte** Annahme explizit: ausgelieferter Build = analysierter Open-Mode-Build.
- Quantitatives Angreiferprofil **einmalig hier** (Events/Tag, Min-Gaps) — Generator (Abschn. 7.3.1) setzt es nur um.

## 4.3 Risikoanalyse

- „Wie wahrscheinlich ist der Angriff?" als eigene Lieferleistung.
- (a) Eintrittswahrscheinlichkeit: Funkreichweite, nötiges Können, Topologie, Motivation.
- (b) Schadenspotenzial & Skalierbarkeit (Belohnung + Hygiene-Kennzahlen; viele Badges).
- Likelihood × Impact. Verhältnismäßigkeit/Überwachungsdruck → Abschn. 9.4.
- Abgrenzung zu Abschn. 8.7: hier Risiko des Angriffs an sich (detektorunabhängig).

## Hinweise

- Firmware-Permission korrekt benennen: 0xBEEF Write `SET_OPEN`, 0xFEEB Read `SET_OPEN` (Write `NO_ACCESS`).
