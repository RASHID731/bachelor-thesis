# Checkliste: Kapitel 3 — Verwandte Arbeiten

Arbeitsnotiz — *was* in jedem Abschnitt abgedeckt sein soll. Nicht Teil des LaTeX-Builds.
Thematisch gruppieren, mit der präzisen Forschungslücke abschließen. Verfahrenswahl → Kap. 7,
Prävention vs. Detektion → Kap. 5.

## 3.1 Maschinelles Lernen zur Betrugserkennung

- Die ML-Paper als Werkzeugkasten-Hintergrund; überwacht vs. unüberwacht (inkl. Isolation Forest).
- Zwei Querschnittsthemen: Knappheit gelabelter Betrugsdaten, starke Klassenungleichheit →
  motivieren synthetische Daten + unüberwacht (Verweis Kap. 6/7).
- `\cite{ali2022financial}`, `\cite{mutemi2024ecommerce}`. Keine Algorithmen-Detailvergleiche (→ Kap. 7).

## 3.2 Betrugserkennung im Gesundheitswesen

- Domänennächste Arbeit: `\cite{prova2024healthcare}` (Claims; RF, XGBoost, SVM, Isolation Forest, DL).
- Präzedenz für die Methodenwahl, **ohne** sie zu rechtfertigen (→ Abschn. 7.2).
- Datentyp-Unterschied (Claims/Billing vs. BLE-Ereignisstrom) als Brücke zur Lücke.

## 3.3 BLE-Spoofing und Manipulation von Compliance-Erfassungssystemen

- BLE-Advertising-/GATT-Spoofing, Schwäche offener/unauthentifizierter BLE-Writes.
- Elektronische Händehygiene-Compliance-Systeme und Gaming automatischer Kennzahlen.
- BLE-Sicherheitsmechanik nur deskriptiv (Tiefe in Abschn. 4.1).

## 3.4 Abgrenzung und Forschungslücke

- Synthese der Lücke: BLE-gebuchter Belohnungsbetrug, byte-identisches Ereignis, Insider mit
  legitimem Zugriff (Prävention per Auth unzureichend → Verweis Abschn. 5.5).
- Beitrag: unüberwachter Isolation-Forest-Detektor + Angriffsprototyp.

## Hinweise

- 3.3-Quellen ergänzt und zitiert: BLE-Spoofing (Ryan 2013; BLESA/Wu et al. 2020),
  Händehygiene-Compliance (Wang et al. 2021).
- DOI-Tippfehler korrigiert (gegen die Quell-PDFs verifiziert): prova `…10696476`,
  mutemi `…9020023`.
