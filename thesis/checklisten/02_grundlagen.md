# Checkliste: Kapitel 2 — Grundlagen

Arbeitsnotiz — *was* in jedem Abschnitt abgedeckt sein soll. Nicht Teil des LaTeX-Builds.
Nur das geteilte, szenarioneutrale Fundament — szenariospezifisches Wissen kommt
just-in-time im jeweiligen Kapitel (BLE-Sicherheit in Kap. 4, Algorithmen in Kap. 7).

## 2.1 Das DiSH-O-Klin-System: Aufbau und Funktionsweise

- Die Belohnungsidee im Hygienekontext (das „Warum" als Fundament, nicht nur Motivation).
- Drei-Komponenten-Topologie: Spender + Badge + Cloud.
- Ereignis-Lebenszyklus: Desinfektion → BLE-Buchungssatz auf dem Badge → belohnungsrelevanter
  Zähler entsteht **cloud-seitig**.
- Liefert die Topologie, auf die Angriff (Kap. 4) und Detektor (Kap. 6) aufsetzen.

## 2.2 Bluetooth Low Energy (deskriptiv)

- Nur so tief wie nötig, um die **erfassten Daten** zu verstehen: Advertising,
  Rollen Central/Peripheral, GATT-Write als Buchungsmechanismus.
- Ereignisse sind als Advertisements mit RSSI beobachtbar; pro Ereignis nur
  Zeitstempel + Spender-ID (RSSI nur mit Sniffer).
- **Keine** adversarialen/Sicherheitsaspekte hier → Verweis auf Kap. 4.

## 2.3 Betrugs- und Anomalieerkennung

- Nur die Problemklasse: Einzelereignis nicht prüfbar → verhaltensbasierte,
  **unüberwachte** Erkennung (keine bestätigten Betrugslabels).
- Begriffe Anomalie-Score / Normalcluster konzeptionell einführen.
- Verfahrenswahl → Kap. 7; einschlägige Literatur → Kap. 3.

## Hinweise

- Quellen ergänzt und zitiert: BLE-Standardreferenz (Bluetooth Core Specification 5.4)
  in 2.2, Anomalieerkennungs-Survey (Chandola et al. 2009) in 2.3.
