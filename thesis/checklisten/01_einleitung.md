# Checkliste: Kapitel 1 — Einleitung

Arbeitsnotiz — *was* in jedem Abschnitt abgedeckt sein soll. Nicht Teil des
LaTeX-Builds. Beim Ausschreiben Punkt für Punkt abhaken.

---

## Vorspann (kurzer Absatz vor 1.1)

- Trichtert in wenigen Sätzen von der Motivation über das Problem zur Forschungsfrage.
- Setzt die Szene: Klinik, Händehygiene, DiSH-O-Klin belohnt Desinfektionen.
- Kündigt den Aufbau an: erst der Angriff (Bedrohung), dann die Detektion (Lösung).
- Pflanzt den Insider-Aspekt **rein deskriptiv** ein; das Argument *Prävention vs.
  Detektion* bleibt dem Proof of Concept (Kap. 5) vorbehalten.

## 1.1 Motivation

- Händehygiene als Patientensicherheits-/Infektionsschutzproblem: nosokomiale
  Infektionen, WHO „5 Momente der Händehygiene", in der Praxis chronisch niedrige
  Compliance.
- DiSH-O-Klin als Anreizsystem: personalisierte Namensschilder belohnen Pflegekräfte
  für jede Desinfektion, die per BLE-Signal gezählt wird.
- Die Prämie/Bonuspunkte schaffen einen extrinsischen Anreiz zu desinfizieren.
- **Kernpunkt:** eine *ehrliche* Ereigniszählung ist das Fundament des Systems — ohne
  vertrauenswürdige Zählung ist der Anreiz wertlos oder kontraproduktiv.
- Breiterer Kontext: automatisierte/gamifizierte Compliance-Kennzahlen verbreiten sich;
  ihre Manipulierbarkeit ist wenig untersucht.
- **Abgrenzung:** keine Systeminterna (Komponenten, Protokoll, Cloud) — die gehören in
  die Grundlagen (Kap. 2); hier nur das „Warum".

## 1.2 Problemstellung

- Der Belohnungsanreiz erzeugt einen Betrugsanreiz: Prämie ohne tatsächliche
  Desinfektion.
- Konkret: ein einfaches BLE-Programm (Laptop/Smartphone) fälscht Buchungspakete, das
  Badge registriert erfundene Ereignisse (Angriff hier nur **benennen**; Details in
  Kap. 4/5).
- **Kernasymmetrie:** ein gefälschtes Ereignis ist byte-identisch zum echten — kein
  einzelnes Ereignis ist für sich prüfbar.
- **Folge:** Betrug ist auf Ereignisebene unsichtbar und zeigt sich nur im *Muster über
  die Zeit* (Anzahl, Abstände, Tagesverteilung) — genau hier setzt die Arbeit an.
- Der gefährliche Akteur ist ein **Insider**: die legitime, badge-tragende Pflegekraft
  (deskriptiv; die Konsequenz für Authentifizierung folgt in Kap. 5).
- Die **Lücke:** das System hat keinen Mechanismus, ehrliche von fabrizierten Prämien zu
  unterscheiden.

## 1.3 Zielsetzung und Forschungsfrage

- **Eine** präzise Leitfrage formulieren, z. B.: „Lässt sich BLE-gebuchter
  Prämienbetrug allein aus dem Ereignismuster je Badge und Tag erkennen — gegeben nur
  Zeitstempel und Badge-Kennung (sowie RSSI bei Sniffer-Betrieb) und ohne bestätigte
  Betrugsfälle?"
- Konkrete **Teilziele** aus der Aufgabenstellung:
  - den Spoofing-Angriff verstehen und implementieren (→ synthetische Betrugsdaten),
  - das BLE-Protokoll so weit verstehen, dass klar ist, welche Daten je Ereignis
    verfügbar sind und wie ein Ereignis protokolliert wird,
  - Risikoanalyse: wie wahrscheinlich ist ein solcher Angriff,
  - den Detektor bauen und mit konkreten KPIs messen (Precision, Recall, …),
  - Verbesserungs- und Erweiterungsmöglichkeiten aufzeigen.
- Zentrale methodische **Beschränkung:** unüberwacht — keine Labels; das Modell lernt nur
  das Normalverhalten.
- **Scope/Abgrenzung:** nicht Ziel sind die Reparatur/Absicherung des Protokolls, ein
  Live-Deployment oder eine juristische Vollprüfung.

## 1.4 Beitrag der Arbeit

- **Zwei Säulen:**
  1. Angriffsprototyp: BLE-Spoofer mit Web-Konsole, auf realer Hardware (Logic Way,
     nRF52832) demonstriert; erzeugt die synthetischen Betrugsdaten für die Evaluation.
  2. Detektor: unüberwachter Isolation Forest über Merkmale je Badge und Tag (`count`,
     `median_gap`, `hourly_entropy`, `rssi_std`).
- Das zentrale Ergebnis **genau einmal** als knapper Vorwärtsverweis auf die Evaluation
  (Kap. 8), ohne Detailzahlen.
- Optionale Nebenbeiträge knapp: Einsicht zur Datenebene (Cloud vs. Sniffer),
  Datenschutz-Abwägung.
- Fokus auf das, *was* gebaut/gefunden wurde — nicht, *wo* es berichtet wird (das ist 1.5).

## 1.5 Aufbau der Arbeit

- Ein kurzer Absatz je Stufe des Aufbaus, jeweils mit Verweis:
  - Fundament: Grundlagen (Kap. 2), Verwandte Arbeiten (Kap. 3).
  - Bedrohung: Bedrohungsmodell (Kap. 4), Proof of Concept (Kap. 5) — der Angriff ist
    real und auf Protokollebene nicht präventiv lösbar.
  - Lösung/Detektion: Datengrundlage (Kap. 6), Methodik und Implementierung (Kap. 7),
    Evaluation (Kap. 8).
  - Abschluss: Diskussion (Kap. 9), Fazit (Kap. 10); Anhang (A) erwähnen.
- Nur *wo* berichtet wird, nicht *was* (keine Dopplung mit 1.1–1.4).
- Im finalen Text als **Fließabsatz** formulieren, nicht als Liste.

---

## Genauigkeits-Hinweise (für die Überarbeitung)

- **3 vs. 4 Merkmale:** der Code berechnet **vier** Merkmale; das vierte ist `rssi_std`
  (RSSI-Streuung), und es ist das fragile, sniffer-abhängige. In 1.4 entweder vier nennen
  (Code-treu) oder bewusst nur drei (dann ist die Auslassung eine Designentscheidung,
  vgl. Ablation in Kap. 8).
- **„Median", nicht „Medien":** das Merkmal ist der *Median*-Abstand der Zeit.
- **Aufbau aktuell halten:** die Gliederung muss die echten 10 Kapitel + Anhang in der
  threat→solution-Reihenfolge widerspiegeln (inkl. Bedrohungsmodell, Proof of Concept,
  Diskussion).
- **Angriffssäule nicht vergessen:** die Einleitung muss erwähnen, dass die Arbeit auch
  den Angriff *baut* — nicht nur den Detektor.
- **Welches Modell ist die Headline?** 4- vs. 3-Merkmal (nach der Ablation, Kap. 8) muss
  feststehen, bevor in 1.4 ein Ergebnis zitiert wird.
