# Checkliste: Anhang

Arbeitsnotiz — *was* in jedem Abschnitt abgedeckt sein soll. Nicht Teil des LaTeX-Builds.
Beherbergt verifizierbare, traglastige Artefakte, die die Kapitel stützen, ohne sie zu überladen.
Jeder Abschnitt erhält ein `\label`; die Body-Kapitel verweisen per `\ref` hierher.

## A.1 BLE-Protokoll: Referenz der Buchungs-Frames

- 21-Byte `CMD_NEW_BOOKING` (0xA1) byte-für-byte und `CMD_SET_USER` (0xA5) Pseudo-Record.
- GATT-/Command-Tabelle (Service 0xABCD, Write 0xBEEF offen, Read 0xFEEB). Das 32-Byte-Rücklese-Layout (`tx_buf`) ist nicht als eigene Tabelle aufgenommen.
- Referenziert aus Abschn. 4.1 / 5.1 / 5.2.

## A.2 Definition und Formeln der vier Merkmale

- `count`, `median_gap`, `hourly_entropy` (Shannon, Basis 2, 24 Buckets), `rssi_std`; Drop-Regel `MIN_EVENTS_PER_DAY`.
- Hält Abschn. 6.3 prosaarm; von dort referenziert.

## A.3 Auszug der Merkmalstabelle (normal gegen Betrug)

- booktabs-Auszug aus `test_features.csv` (einige Normal-Badge-Tage gegen die zwei Fraud-IDs).
- Stützt Kap. 8 und Abschn. 6.3.

## A.4 Quelltext des Angriffsprototyps

- `\lstinputlisting` der Spoofer-Dateien (`nametag_lib.py`, `nametag_spoofer.py`; optional `nametag_probe.py`).
- Referenziert aus Abschn. 5.4.

## A.5 Quelltext der Detektor-Pipeline

- `\lstinputlisting` von `generate_synthetic.py` und `aggregate.py`; `requirements.txt` (fehlende Versions-Pins).
- Macht „kein `dispenser_id`" und „rohe Badge-IDs" verifizierbar; stützt Kap. 6/7 und Abschn. 9.3.

## A.6 Ergänzende Abbildungen — bewusst entfallen

- Ursprünglich als Vollauflösungs-Duplikate der Detektor-Plots geplant.
- **Verworfen:** die Ergebnis-Plots stehen bereits im Haupttext (Kap. 6/8); ein Duplikat-Anhang
  entfällt bewusst (Hinweis am Ende von `anhang.tex`).
