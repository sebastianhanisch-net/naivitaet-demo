# Der Preis der Naivität – Faustregeln gegen die schlimmste Störung – Streamlit-Demo

**[→ Demo live ausprobieren](https://sebastianhanisch-naivitaet-demo.streamlit.app/)**

Stück 4 der Linie **Bilevel und Interdiktion** in der „Konzepte“-Reihe für die Website „Sebastian Hanisch – Operations Research und Machine Learning“. Ein Fahrzeug nimmt immer den kürzesten Weg von Start nach Ziel, eine Störung (Baustelle, Sperrung) trifft höchstens k Kanten und wählt zuerst: ein Zwei-Ebenen-Problem (Bilevel). Die Demo misst, wie viel des schlimmsten Falls eine Faustregel findet, die die Reaktion des Fahrzeugs gar nicht oder nur teilweise mitrechnet. Der exakte Maßstab ist eine Verzweigung auf den Kanten des aktuell kürzesten Weges. Alle Netze sind erfunden, die Demo gibt keine Beratung für reale Netze. Verwandte, schon veröffentlichte Demos: `robustheit-demo`, `routenresilienz-demo`, `haertung-demo`, `centrality-demo`, `robust-opt-demo`, `menger-demo`; die übrigen Stücke der Linie werden hier nur beim Namen genannt, ohne Link.

Adresse der App (noch nicht ausgeliefert): `sebastianhanisch-naivitaet-demo`, Repository `github.com/sebastianhanisch-net/naivitaet-demo`.

## Warum dieses Problem

Wer eine Straße sperrt oder verteidigt, wählt oft nach einfachen Regeln: die Kante mit der größten Verzögerung, die „wichtigste“ Kante (Betweenness), die Kante mit der größten Einzelwirkung. Das Fahrzeug weicht aber aus. **Kernfrage:** Wie viel des schlimmsten Falls findet die Regel, und was kostet es, die Reaktion nur teilweise zu rechnen?

## Modell

Ungerichtetes Netz mit ganzzahligen Fahrzeiten, ein Start-Ziel-Paar, Störung von höchstens k Kanten (k bis 4). **Verzögerung:** die gestörte Kante braucht d_e länger (mild: 1 bis 10, stark: 10 bis 40). **Entfernung:** die Kante fällt weg; sind Start und Ziel getrennt, ist die Weglänge unendlich. Bei mehreren gleich kurzen Wegen ändert die Wahl des Fahrzeugs die Weglänge nicht: Der Wert des Optimums ist eindeutig, die Menge der besten Störungen und der gefahrene Weg nicht (die Demo zeigt „eine von möglicherweise mehreren“). Formeln stehen im 📐-Expander der App.

**Netzfamilien** (alle erfunden, Fahrzeit je Kante 1 bis 10, sofern nicht anders genannt):

| Familie | Kanten | Beschreibung |
|---|---|---|
| Gitter 5×5 | 40 | Start und Ziel in den Ecken |
| Gitter 5×5 innen | 40 | Start (Knoten 6) und Ziel (Knoten 18) im Inneren; Kantenzusammenhang λ = 4 |
| Hub-Netz | 46 | 4 Hubs untereinander verbunden (6 Kanten, Fahrzeit 1 bis 3), 16 Speichen an je zwei Hubs (32 Kanten, Fahrzeit 3 bis 10), 8 Speiche-Speiche-Kanten (Fahrzeit 2 bis 10); Start und Ziel sind zwei Speichen ohne gemeinsamen Hub |
| Zufallsnetz 30/60 | 60 | 30 Knoten, 60 Kanten |
| Gitter 8×8 | 112 | nur als eingefrorene Messreihe |

**Regeln** (jede wählt höchstens k Kanten, danach rechnet die Demo die Weglänge exakt):

| Regel | Welche Kanten | Kennt vom Fahrzeug |
|---|---|---|
| Zufall | k zufällige Kanten (Mittel über 20 Ziehungen) | nichts |
| Betweenness | größte Kantenbetweenness, einmal vor der Störung gerechnet (statisch, global, nach Fahrzeit gewichtet) | nichts |
| größte Verzögerung | von den Kanten des unversehrten kürzesten Weges P0 die k mit der größten Verzögerung | nur bei Verzögerung |
| Einzelwirkung | von den Kanten von P0 die k mit der größten Wirkung als einzelne Störung | den Umweg je Kante einzeln |
| Wegteilmenge | jede k-Teilmenge der Kanten von P0, mit der exakten Reaktion bewertet | die Reaktion exakt, aber nur Kandidaten auf P0; **keine einfache Faustregel** |
| gierig | k-mal die Kante des aktuell kürzesten Weges mit der größten Wirkung, Weg danach neu | die Reaktion Schritt für Schritt |
| gierig (Anfangsweg) | wie gierig, aber Kandidaten nur auf P0 | Kontrolle, trennt „Neuberechnung“ von „Kandidatenmenge“ |

**Maße.** *Anteil* = Σ Zuwachs der Weglänge durch die Regel ÷ Σ Zuwachs durch das Optimum über die Instanzen einer Zelle (Zuwachs = Weglänge nach der Störung minus Weglänge ohne Störung). *Treffer* = die Weglänge gleicht dem Optimum. *Läufe* = Dijkstra-Läufe, die die Regel zur Auswahl braucht (die Betweenness rechnet stattdessen von jedem Knoten aus, das zählt getrennt und wird nicht addiert). Das Weglängen-Verhältnis (Σ Länge der Regel ÷ Σ Länge des Optimums) kommt nur als Falle in Experiment 4 vor.

## Methodik

- **Gleichstände** entscheidet der Gleichstands-Seed (zufällige Störung der Fahrzeiten bei der Wegwahl, Zufallsziehung bei gleichem Schlüssel), nie die Reihenfolge der Kanten.
- **Exakter Maßstab:** Verzweigung auf den Kanten des aktuell kürzesten Weges mit geschützten Kanten. Im Test: Aufzählung aller Kantenmengen mit einem zweiten Verfahren (Bellman-Ford) und Dualisierung als gemischt-ganzzahliges Programm (`scipy.optimize.milp`, Lücke 0, Status geprüft).
- **Eingefrorene Messreihen** (`daten/*.json`, Erzeuger `tools/nvt_make_tables.py`, dort stehen die Entscheidungsregeln K1 bis K10 vor dem Messlauf): `haupt` (Gitter 5×5, Hub-Netz, Zufallsnetz; mild und stark; je Zelle 300 Instanzen, k = 1 bis 4, sechs Gleichstands-Seeds; mild und stark mit getrennten Zufalls-Seeds), `wiederholung` (andere Instanzen, ein Gleichstands-Seed), `gitter8` (100 Instanzen), `entfernung` (Gitter innen, Zufallsnetz, Hub-Netz, je 100 Instanzen, dieselben Instanzen mit Entfernung, mild und stark), `skala` (Fahrzeiten bis 3, 10, 100). `tools/nvt_make_tables.py --check` rechnet die ersten Instanzen jeder Zelle nach, `--check --alle` alle.
- **Live gerechnet** wird eine Instanz mit allen Regeln und dem Optimum (Gitter 5×5, Hub-Netz, Zufallsnetz 30/60: lokal bei k = 4 zwischen 0,01 und 0,04 Sekunden gemessen, ohne Netzdarstellung; Zeiten werden nicht geprüft, in der Cloud nicht gemessen) sowie die kleinen konstruierten Netze von Experiment 3 und 4.

## Befunde (gemessen, keine Behauptungen)

Alle Zahlen stehen in `tests/test_claims.py` (die Tabellenzeilen unten werden dort aus den Messreihen gebaut und wörtlich in dieser Datei gesucht; `tools/nvt_readme_zeilen.py` druckt sie). Stichproben: Hauptreihe je Familie und Stärke 300 Instanzen, also 900 je Stärke; die Rangfolge hält auch in der Wiederholung mit anderen Instanzen.

### 1. Die Treppe der Regeln

Anteil je Regel, drei Familien zusammen (900 Instanzen je Stärke):

| Regel | mild k = 2 | mild k = 3 | mild k = 4 | stark k = 2 | stark k = 3 | stark k = 4 |
|---|---|---|---|---|---|---|
| Zufall | 0,08 | 0,09 | 0,10 | 0,04 | 0,05 | 0,05 |
| Betweenness | 0,25 | 0,27 | 0,27 | 0,11 | 0,11 | 0,11 |
| größte Verzögerung | 0,60 | 0,58 | 0,54 | 0,31 | 0,30 | 0,28 |
| Einzelwirkung | 0,77 | 0,66 | 0,58 | 0,49 | 0,39 | 0,32 |
| Wegteilmenge | 0,85 | 0,72 | 0,62 | 0,53 | 0,42 | 0,34 |
| gierig (Anfangsweg) | 0,84 | 0,71 | 0,62 | 0,53 | 0,42 | 0,34 |
| gierig | 0,94 | 0,91 | 0,89 | 0,78 | 0,80 | 0,79 |

Die Reihenfolge Betweenness < größte Verzögerung < Einzelwirkung < Wegteilmenge < gierig gilt für die über drei Familien gepoolten Anteile in allen sechs Zellen (Stärke mal k = 2 bis 4) streng, in der Hauptreihe und in der Wiederholung; je Familie gilt sie nicht streng (im Hub-Netz fallen bei k = 4 größte Verzögerung, Einzelwirkung und Wegteilmenge zusammen, siehe Abschnitt 2). Der Zufall liegt darunter. Die Wegteilmenge ist **keine einfache Faustregel**: Sie bewertet jede k-Teilmenge der Wegkanten mit der exakten Reaktion. Dass sie hinter dem gierigen Verfahren zurückbleibt, ist deshalb das eigentliche Ergebnis.

Treffer des Optimums (von je 900 Instanzen):

| Regel | mild k = 1 | mild k = 2 | mild k = 3 | mild k = 4 | stark k = 1 | stark k = 2 | stark k = 3 | stark k = 4 |
|---|---|---|---|---|---|---|---|---|
| Betweenness | 109 | 14 | 5 | 1 | 115 | 3 | 1 | 0 |
| größte Verzögerung | 438 | 163 | 57 | 36 | 332 | 32 | 6 | 3 |
| Einzelwirkung | 900 | 375 | 109 | 43 | 900 | 161 | 42 | 7 |
| Wegteilmenge | 900 | 522 | 196 | 67 | 900 | 177 | 49 | 11 |
| gierig (Anfangsweg) | 900 | 514 | 184 | 62 | 900 | 174 | 48 | 10 |
| gierig | 900 | 731 | 570 | 441 | 900 | 522 | 419 | 330 |

Bei k = 1 treffen Einzelwirkung, Wegteilmenge und gierig das Optimum in allen 900 Instanzen je Stärke (ein Satz: eine einzelne Störung wirkt nur auf dem kürzesten Weg; kein Messbefund). Ab k = 2 zählt der Treffer: gierig trifft das Optimum in 3.013 von 5.400 Fällen (k = 2 bis 4, mild und stark). Je Instanz ist gierig länger als die Wegteilmenge in 3.838, gleich in 1.460, kürzer in 102 von 5.400 Fällen. 0 von 259.200 Werten liegen über dem Optimum (0 von 43.200 Werten liegen über dem Optimum (Wiederholung)).

**Kontrolle der Kandidatenmenge.** Abstand zwischen gierig (Anfangsweg) und Wegteilmenge höchstens 0,006, Abstand zwischen gierig und gierig (Anfangsweg) mindestens 0,099 (in allen sechs Zellen). Das passt dazu, dass die Neuberechnung des Weges zählt und nicht die Menge der Kandidaten allein. Eine Ursache für andere Netze ist nicht gemessen; die Schranke 0,10 der Entscheidungsregel K4 wird in einer Zelle (mild, k = 2: 0,099) knapp verfehlt, deshalb steht hier nur die Messung und kein Satz der Form „die Lücke kommt von …“.

### 2. Die Familie ist ein Regler

Anteil je Familie bei k = 4 (jeweils 300 Instanzen):

| Familie | Stärke | Betweenness | größte Verzögerung | Einzelwirkung | Wegteilmenge | gierig (Anfangsweg) | gierig |
|---|---|---|---|---|---|---|---|
| Gitter 5×5 | mild | 0,35 | 0,48 | 0,55 | 0,63 | 0,62 | 0,86 |
| Gitter 5×5 | stark | 0,15 | 0,18 | 0,23 | 0,28 | 0,27 | 0,73 |
| Hub-Netz | mild | 0,19 | 0,47 | 0,47 | 0,47 | 0,47 | 0,90 |
| Hub-Netz | stark | 0,07 | 0,16 | 0,16 | 0,16 | 0,16 | 0,81 |
| Zufallsnetz 30/60 | mild | 0,24 | 0,64 | 0,67 | 0,70 | 0,70 | 0,91 |
| Zufallsnetz 30/60 | stark | 0,09 | 0,45 | 0,51 | 0,53 | 0,52 | 0,85 |

Die gepoolte Zahl verdeckt die Unterschiede. Im Hub-Netz fallen größte Verzögerung, Einzelwirkung und Wegteilmenge zusammen, sobald der kürzeste Weg höchstens k Kanten hat: Dann ist die Wegteilmenge die Menge aller Wegkanten (sie hat nur eine Wahl) und die größte Verzögerung trifft dieselben Kanten. Im Hub-Netz mit milder Verzögerung hat der kürzeste Weg höchstens k Kanten in 35 Instanzen bei k = 2, in 277 bei k = 3 und in 299 bei k = 4 (von je 300); in allen diesen Instanzen haben größte Verzögerung und Wegteilmenge dieselbe Weglänge (Test, mild und stark, k = 2 bis 4). Das gilt für Hub-Netze dieser Bauart (kurze Wege über Hubs), nicht für jedes Netz; gierig liegt dort trotzdem weit darüber.

Dijkstra-Läufe zur Auswahl bei k = 4, Median (größter Wert); der exakte Maßstab kostet je Familie sehr verschieden viel:

| Familie | Optimum mild | Optimum stark | Wegteilmenge mild | gierig mild | Einzelwirkung mild |
|---|---|---|---|---|---|
| Gitter 5×5 | 848,5 (1.949) | 1.340,5 (2.397) | 71 (211) | 34 (40) | 9 (11) |
| Hub-Netz | 49,5 (119) | 69 (146) | 2 (6) | 14 (20) | 4 (6) |
| Zufallsnetz 30/60 | 199,5 (1.198) | 345 (945) | 6 (127) | 22 (32) | 6 (10) |
| alle drei Familien | 199,5 (1.949) | 345 (2.397) | 6 (211) | 22 (40) | 6 (11) |

Gitter 8×8 (112 Kanten, je Stärke 100 Instanzen): der exakte Maßstab wächst stark.

| k | Optimum mild, Läufe Median (größter Wert) | Optimum stark, Läufe Median (größter Wert) |
|---|---|---|
| 2 | 134 (180) | 146,5 (229) |
| 3 | 950,5 (1.637) | 1.174,5 (1.982) |
| 4 | 6.050 (12.910) | 8.544 (15.744) |

Anteil auf Gitter 8×8, 100 Instanzen je Stärke: Die Rangfolge der Treppe bleibt in allen sechs Zellen. Die Wegteilmenge liegt bei milder Verzögerung und k = 2 nahe am Optimum, bei starker Verzögerung nicht.

| Regel | mild k = 2 | mild k = 3 | mild k = 4 | stark k = 2 | stark k = 3 | stark k = 4 |
|---|---|---|---|---|---|---|
| Zufall | 0,07 | 0,07 | 0,08 | 0,03 | 0,03 | 0,03 |
| Betweenness | 0,35 | 0,31 | 0,29 | 0,13 | 0,14 | 0,13 |
| größte Verzögerung | 0,49 | 0,48 | 0,51 | 0,19 | 0,19 | 0,18 |
| Einzelwirkung | 0,80 | 0,68 | 0,61 | 0,39 | 0,33 | 0,27 |
| Wegteilmenge | 0,94 | 0,85 | 0,75 | 0,47 | 0,43 | 0,35 |
| gierig (Anfangsweg) | 0,94 | 0,84 | 0,73 | 0,46 | 0,41 | 0,34 |
| gierig | 0,95 | 0,92 | 0,87 | 0,69 | 0,75 | 0,72 |

(Über k ist der Anteil nicht bei jeder Regel monoton: Auf Gitter 8×8 steigt die größte Verzögerung bei mild von k = 3 (0,48) auf k = 4 (0,51).)

### 3. Entfernung statt Verzögerung

Kantenzusammenhang λ der Instanzen (100 je Familie):

| Familie | λ = 1 | λ = 2 | λ = 3 | λ = 4 | λ = 5 |
|---|---|---|---|---|---|
| Gitter 5×5 innen | 0 | 0 | 0 | 100 | 0 |
| Zufallsnetz 30/60 | 53 | 38 | 6 | 3 | 0 |
| Hub-Netz | 0 | 55 | 43 | 1 | 1 |

Für k kleiner als λ liegt Entfernung dicht an der starken Verzögerung (Anteil, drei Familien zusammen, nur Instanzen mit k < λ, dieselben Instanzen):

| k | Instanzen mit k < λ | Variante | gierig | Wegteilmenge | Einzelwirkung | Betweenness |
|---|---|---|---|---|---|---|
| 1 | 247 | Entfernung | 1,00 | 1,00 | 1,00 | 0,37 |
| 1 | 247 | Verzögerung stark | 1,00 | 1,00 | 1,00 | 0,37 |
| 1 | 247 | Verzögerung mild | 1,00 | 1,00 | 1,00 | 0,35 |
| 2 | 154 | Entfernung | 0,89 | 0,60 | 0,53 | 0,34 |
| 2 | 154 | Verzögerung stark | 0,89 | 0,61 | 0,54 | 0,34 |
| 2 | 154 | Verzögerung mild | 0,94 | 0,81 | 0,74 | 0,42 |
| 3 | 105 | Entfernung | 0,82 | 0,39 | 0,37 | 0,33 |
| 3 | 105 | Verzögerung stark | 0,83 | 0,41 | 0,39 | 0,34 |
| 3 | 105 | Verzögerung mild | 0,90 | 0,63 | 0,61 | 0,46 |

Bei k = 4 gibt es nur eine Instanz mit k < λ; dort wird nichts behauptet. Bei k = λ geht es nur noch ums Trennen (Zahl der Instanzen, in denen die Regel Start und Ziel trennt; das Optimum ist dort unendlich):

| Kantenzusammenhang λ = k | Instanzen | gierig | Wegteilmenge | Einzelwirkung | Betweenness |
|---|---|---|---|---|---|
| 1 | 53 | 53 | 53 | 53 | 1 |
| 2 | 93 | 46 | 0 | 0 | 0 |
| 3 | 49 | 26 | 0 | 0 | 0 |
| 4 | 104 | 30 | 0 | 0 | 0 |

Bei λ = 1 liegt die Brücke immer auf dem kürzesten Weg, also trennen alle Regeln, die Wegkanten wählen. Bei λ = 2 und k = 2 können Einzelwirkung und Wegteilmenge nie trennen (Schnittargument: ein einfacher Weg kreuzt einen Schnitt aus zwei Kanten ungerade oft, also genau einmal; im Test an allen 93 Instanzen und unter vier Gleichstands-Seeds bestätigt). Die gierige Regel trennt in einem Teil der Instanzen, kann aber auch hier verfehlen, obwohl ein trennender Schnitt existiert.

### 4. Gleichstände und Fahrzeitspannweite

| Familie | Instanzen | mehr als ein kürzester Weg | Gleichstand der Betweenness an der Auswahlgrenze | gierig schwankt über sechs Seeds |
|---|---|---|---|---|
| Gitter 5×5 | 300 | 70 | 13 | 218 |
| Hub-Netz | 300 | 83 | 84 | 152 |
| Zufallsnetz 30/60 | 300 | 49 | 5 | 175 |

(Verzögerung mild, k = 4.) Instanzen mit mehr als einem kürzesten Weg (mild, von je 300): Gitter 5×5 70, Hub-Netz 83, Zufallsnetz 30/60 49. Auf einer einzelnen Instanz schwankt die Weglänge von gierig oft mit dem Gleichstands-Seed; die Rangfolge der Treppe nicht: Rangfolge in 6 von 6 Zellen unter allen sechs Gleichstands-Seeds, größte Spannweite des Anteils 0,015.

Fahrzeitspannweite (Gitter 5×5 und Zufallsnetz, je 100 Instanzen; Fahrzeiten 1 bis cmax, milde Verzögerung 1 bis cmax, starke cmax bis 4·cmax; k = 4):

| Stärke | cmax | Instanzen mit mehreren kürzesten Wegen | Betweenness | größte Verzögerung | Einzelwirkung | Wegteilmenge | gierig |
|---|---|---|---|---|---|---|---|
| mild | 3 | 105 von 200 | 0,27 | 0,54 | 0,58 | 0,64 | 0,85 |
| mild | 10 | 47 von 200 | 0,30 | 0,56 | 0,62 | 0,67 | 0,88 |
| mild | 100 | 9 von 200 | 0,29 | 0,57 | 0,62 | 0,67 | 0,90 |
| stark | 3 | 104 von 200 | 0,13 | 0,33 | 0,37 | 0,40 | 0,74 |
| stark | 10 | 44 von 200 | 0,11 | 0,27 | 0,32 | 0,35 | 0,77 |
| stark | 100 | 3 von 200 | 0,12 | 0,30 | 0,36 | 0,39 | 0,80 |

Rangfolge in 18 von 18 Zeilen, größte Veränderung des Anteils über cmax 0,073 (k = 2 bis 4, mild und stark, über alle Regeln).

### 5. Von Hand nachrechenbar

`handbeispiele` im Test (`tests/test_algorithm.py`): zwei parallele Wege (5 + 5, Verzögerung 10): Optimum 10 + 10·⌊k/p⌋, die Wegteilmenge bleibt bei 10 (Experiment 3). Raute mit Umweg (Experiment 4): Weglänge ohne Störung 3, Einzelstörungen 7, 4, 9, Optimum 9, größte Verzögerung wählt die Kante mit Verzögerung 10 und erreicht 4, Anteil (4 − 3) ÷ (9 − 3) = 1/6; mit Vorlauf 50 vor dem Start 54 ÷ 59 = 0,915 als Weglängen-Verhältnis, der Anteil bleibt 1/6. Vier Wege 10, 12, 15, 20 bei Entfernung: Optima 12, 15, 20, ∞.

## Ehrliche Grenzen

- **Betweenness** ist hier statisch und global (einmal vor der Störung berechnet, ungerichtet, nach Fahrzeit gewichtet). Die adaptive Betweenness (nach jeder Störung neu, auf Start und Ziel bezogen) ist **nicht gemessen**; „die Betweenness ist nutzlos“ gilt nur für diese Regel. Die Knotenvariante der Betweenness gehört nicht zu dieser Demo.
- **Netze** mit 40 bis 112 Kanten, ein Start-Ziel-Paar, k bis 4. Echte Karten, mehrere Paare, größere Budgets und Millionen Kanten sind nicht gemessen; der exakte Maßstab wächst dort stark (Gitter 8×8, k = 4: Median 6.050 Läufe bei milder Verzögerung).
- **Die Deutung** „Parallelwege müssen gemeinsam getroffen werden“ ist nur am konstruierten Zwei-Wege-Netz gemessen (Experiment 3), in den Zufallsnetzen nicht. Warum gierig die Wegteilmenge übertrifft, zeigt nur die Kontrolle „gierig (Anfangsweg)“ auf diesen Netzfamilien.
- **Entfernung** mit λ > 2 auf Zufalls- und Hub-Netz ist selten in der Messreihe (siehe Tabelle der λ-Werte); k = 4 ist dort kaum auswertbar.
- **Die Familie ist ein Regler:** Die Aussagen gelten für die gemessenen Familien; gepoolte Zahlen sind kein Maß für ein einzelnes Netz.
- **Literaturvergleich:** Bei zwei Suchen wurde keine Studie gefunden, die den Abstand von Faustregeln zur exakten schlimmsten Störung auf Zufallsnetzen misst (kein Beleg für Neuheit); Modell und Verfahren der Weg-Interdiktion: Israeli und Wood 2002 (Zusammenfassung gelesen, Original nicht).
- **Darstellung im Browser** (Netz, Hover) ist nur mit dem automatischen Test der App geprüft, nicht mit echten Mausklicks; Rechenzeiten in der Cloud sind nicht gemessen.

## Befunde und Korrekturen gegenüber dem Plan

Der Plan (`PLAN-04-naivitaet.md`) nannte Erwartungen aus einem anderen Generator; die Messung hier ist neu und weicht in Einzelheiten ab:

- **Kein „beste Faustregel“.** Die „beste Wegkante“ (hier Wegteilmenge) rechnet für jede Teilmenge den Fahrzeug-Weg exakt; sie ist keine einfache Faustregel und wird so in der App und hier beschriftet. Titel und Wortlaut folgen dem.
- **Zahlen neu gemessen:** Wegteilmenge mild k = 2/3/4: 0,85/0,72/0,62 (Plan: 0,834/0,703/0,598); gierig 0,94/0,91/0,89 (Plan: 0,925/0,895/0,876). Die Instanzen stammen aus einem anderen Seed-Schema, die Ursache der Abweichung ist nicht gesondert untersucht; die Reihenfolge der Regeln ist gleich.
- **Mild und stark teilen keine Zufalls-Seeds** (im Plan überlappten 200 von 300 Netzen), im Test geprüft.
- **K4:** gierig liegt mindestens 0,099 über gierig (Anfangsweg), die Entscheidungsregel verlangte 0,10; die Ursache wird darum nicht behauptet.
- **Treffer** zählen ab k = 2 (bei k = 1 sind sie ein Satz), und der Treffer von gierig ab k = 2 steht als 3.013 von 5.400.
- **Trennen bei k = λ:** gemessen 46 von 93 (λ = 2), 26 von 49 (λ = 3), 30 von 104 (λ = 4); der Plan nannte andere Zähler aus einer anderen Stichprobe.
- **Läufe je Familie statt gepoolt:** die gepoolte Zahl verdeckt, dass der exakte Maßstab im Gitter hunderte bis tausende Läufe braucht und im Hub-Netz Dutzende.
- **Kontrollregel** gierig (Anfangsweg) ist neu (Leser-Befund A1).

## Tests

207 Tests in `tests/` (`pytest tests -q`). Kern: Handbeispiele H1 bis H6 von Hand, Orakel gegen die Definition (Verzweigung gegen Aufzählung mit Bellman-Ford und gegen die MILP-Dualisierung, Betweenness gegen `networkx` und gegen exakte Brüche), Eigenschaftstests, Randfälle, die Zahlen dieser README gegen die Messreihen (`tests/test_claims.py`), Neu-Rechnen der Messreihen als Stichprobe, Kopie-Test mit gespeichertem Hash für `nvt_rng.py`, Presets, Layout, AppTest-Rauchtest, Footer, Laufzeit-Importe.

## Dateistruktur

| Datei | Zweck |
|---|---|
| `.github/workflows/tests.yml` | CI: Push, Pull Request, wöchentlicher Canary |
| `.gitignore` | venv, Caches, Streamlit-Secrets |
| `.streamlit/config.toml` | Streamlit-Einstellungen (keine Nutzungsstatistik) |
| `app.py` | Streamlit-App |
| `modul_frisch.py` | lädt Hilfsmodule nach einem Update neu (Kopie aus dem Portfolio) |
| `nvt_algorithm.py` | eine Instanz mit allen Regeln und dem exakten Maßstab bewerten |
| `nvt_angriff.py` | exakte schlimmste Störung (Verzweigung), Aufzählung mit Bellman-Ford als zweites Verfahren |
| `nvt_auswertung.py` | Auswertung der Messreihen: Anteil, Treffer, Läufe, Gleichstand |
| `nvt_betweenness.py` | Kantenbetweenness (Brandes), eigene Umsetzung |
| `nvt_constants.py` | Regler-Grenzen, Farben, Presets |
| `nvt_evaluation.py` | Kennzahlen der Instanz, Tabellen der Messreihen, alle Verdikte |
| `nvt_experimente.py` | die kleinen Netze von Experiment 3 und 4 |
| `nvt_layout.py` | fester Kopf (Stylesheet) |
| `nvt_netz.py` | Netzfamilien, Instanzen, Kantenzusammenhang |
| `nvt_presets.py` | Permalink, Presets (Seitenleiste), Zufalls-Seed-Button |
| `nvt_regeln.py` | die Regeln |
| `nvt_rng.py` | SplitMix64 (unveränderte Kopie der Vorlage) |
| `nvt_texts.py` | feste Texte der App |
| `nvt_visualization.py` | Plotly-Abbildungen (Achsen gesperrt) |
| `nvt_weg.py` | kürzester Weg (Dijkstra), Gleichstands-Störung |
| `daten/*.json` | eingefrorene Messreihen |
| `tools/nvt_make_tables.py` | Erzeuger und Prüfer der Messreihen |
| `tools/nvt_readme_zeilen.py` | druckt die Tabellenzeilen der README aus den Messreihen |
| `requirements-dev.txt` | Laufzeit plus pytest, scipy, networkx |
| `requirements.txt` | Laufzeit-Bibliotheken (ungepinnt) |
| `tests/` | siehe Abschnitt Tests |

## Bewusst nicht umgesetzt

Zeilenerzeugung und Benders-Zerlegung für den exakten Angreifer (anderes Stück der Linie); Härtung und Verteidigung; adaptive Betweenness; mehrere Start-Ziel-Paare; echte Karten.

## Lokal ausführen

```
pip install -r requirements.txt
streamlit run app.py
```

Gebaut mit Streamlit, Plotly und NumPy.

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html).
