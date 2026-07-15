# Checkliste: Kapitel 5 — Proof of Concept

Arbeitsnotiz — *was* in jedem Abschnitt abgedeckt sein soll. Nicht Teil des LaTeX-Builds.
Beweist auf realer Hardware, dass der Angriff praktisch funktioniert, und vollzieht den
Prävention-vs-Detektion-Pivot als Kapitelschluss.

## 5.1 Firmware-Analyse

- GATT-Layout: Service 0xABCD, Write 0xBEEF, Read 0xFEEB; `on_write()`-Dispatch nach erstem Byte.
- Kernbeleg: 0xBEEF `SET_OPEN` + Firmware-Kommentar „Open mode only for testing. The final product
  will need encryption." — bestätigt die in Abschn. 4.1 als Modell gesetzte Schwäche.
- Schutzmenü nicht erneut herleiten, nur `SET_OPEN` belegen.

## 5.2 Injektion gefälschter Buchungssätze

- Vorspann: wie ein Fake-Ereignis entsteht. Volle Frame-/GATT-Tabellen → Anhang A.1.

### 5.2.1 CMD_NEW_BOOKING (0xA1)

- 21-Byte-Frame byte-identisch zum echten Spender; Badge stempelt **eigenen** RTC-Zeitstempel.
- Rücklesbar über 0xFEEB; Build 1057 schaltet Felder frei.
- `booking_record_t` / 32-Byte `tx_buf` = was pro Ereignis verfügbar ist.

### 5.2.2 CMD_SET_USER (0xA5)

- Pseudo-Record ohne Sperre und ohne sichtbaren Zähler-Bump; Marker 0xDE 0xAD.
- Relevant für die Detektor-Merkmale (→ Kap. 6); umgeht die 31-s-Sperre.

## 5.3 Die 31-Sekunden-Sperre als Erkennungsgrenze

- Key Finding: beschränkt das Merkmal `median_gap` (trägt nach Kap. 6/8).
- `STATUS_DISINFICTION`; Sperrzeit ist build-abhängig: 15 s im Klinik-Build (`BDH_KLINIK_HGW`,
  `SMILEY_STEP_MS=1500`) vs. ~30 s im Standard-Build (10×3 s) — die gemessenen ~31 s entsprechen dem Standard-Build.
- Harte Untergrenze ~31 s → Decke ~2800 Records/Tag; Bypass via 0xA5-Burst oder `--reset-bypass`.

## 5.4 Werkzeuge des Angriffsprototyps

- CLI-Suite: Recon (scan/probe/inspect), Injektion (Spoofer mit `--count`/`--gap`), Drain (Ground Truth).
- Web-Konsole „Name Tag Attack Console" (FastAPI + SSE); Screenshot `console-ui.png`.
- Volle Listings → Anhang A.4.

## 5.5 Ergebnis und Konsequenz: Prävention vs. Detektion

- **DER PIVOT (T2)** — bewusst hier, nicht in der Diskussion.
- Ergebnis: injiziertes Ereignis ist auf Protokollebene byte-identisch zum echten.
- „Warum nicht verschlüsseln?" in drei Zügen: (1) Krypto/Auth wäre die saubere Prävention des
  externen Angriffs; (2) aber nicht nachrüstbar auf der ausgelieferten Flotte; (3) und löst den
  **Insider** nicht (legitimer Schlüsselhalter; Badge stempelt RTC selbst).
- → verhaltensbasierte Detektion notwendig und komplementär (Defense in Depth); Überleitung zu Kap. 7.
- Privacy by Design (Art. 25 DSGVO) wäre vorzuziehen, scheitert an den Geräten → Verweis Abschn. 9.3.
