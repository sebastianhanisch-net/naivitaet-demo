"""Feste Texte der App (ohne Messzahlen: Zahlen kommen aus der Rechnung, siehe nvt_evaluation, oder stehen in der README mit ihrem Test).

ANNAHMEN steht wörtlich auch in der README; tests/test_texts.py prüft das."""

EINLEITUNG = """
Ein Lieferfahrzeug fährt im Straßennetz von **Start** nach **Ziel** immer den **kürzesten Weg** (der **Folger**, englisch follower). Eine **Störung** (Baustelle, Sperrung) trifft
höchstens **k Kanten**; ihr schlimmster Fall ist der **Angreifer** (englisch interdictor, hier ein Rechenmodell für den Worst Case, nichts weiter). Bei der **Verzögerung** kommt auf
jeder gestörten Kante Fahrzeit dazu, bei der **Entfernung** fällt sie weg. Die Störung wählt zuerst, das Fahrzeug reagiert danach: ein **Bilevel-Problem** mit zwei Ebenen.

**Die Frage:** Wie viel des schlimmsten Falls findet eine **Faustregel**, die die Reaktion des Fahrzeugs gar nicht oder nur teilweise mitrechnet, gegen den **exakten** Angreifer, der sie ganz
mitrechnet? Alle Netze und Zahlen sind erfunden; die Demo zeigt ein Rechenmodell und gibt keine Beratung für reale Netze.

Weiter unten: das **Netz mit den Störungen jeder Regel**, sechs **🔬 Experimente**, **🚧 Wo die Annahmen enden** und der Expander **📐 Mathematische Formulierung**.
"""

SO_FUNKTIONIERT = """
1. **Das Netz.** Ein erfundenes Straßennetz (Gitter, Hub-Netz oder Zufallsnetz, die Tabelle „Netzfamilien“ nennt Kantenzahl und Fahrzeiten) mit Fahrzeiten von 1 bis 10 je Kante, ein Start, ein Ziel.
   Der **Folger** fährt den kürzesten Weg. Bei mehreren gleich kurzen Wegen ändert seine Wahl die Weglänge **nicht**: Der Wert ist eindeutig, die gefahrene Strecke und die Menge der besten Störungen nicht.
2. **Die Störung.** Höchstens **k Kanten**. **Verzögerung (englisch delay):** die gestörte Kante braucht d_e länger (mild: 1 bis 10, stark: 10 bis 40). **Entfernung (englisch removal):** die Kante fällt weg;
   sind Start und Ziel dann getrennt, ist die Weglänge unendlich. Die Störung maximiert die Weglänge (Nullsumme).
3. **Die Regeln.** Jede wählt k Kanten, danach rechnet die Demo die Weglänge **exakt** (der Folger reagiert):

| Regel | Welche k Kanten | Was sie vom Folger weiß |
|---|---|---|
| **Zufall** | k zufällige Kanten (Mittel über 20 Ziehungen) | nichts |
| **Betweenness** | die k Kanten mit der größten Kantenbetweenness (nach Fahrzeit gewichtet, einmal vor der Störung gerechnet, über alle Knotenpaare; die Regel kennt Start und Ziel nicht) | nichts: statisch und global |
| **größte Verzögerung** | von den Kanten des unversehrten kürzesten Weges P0 die k mit der größten Verzögerung | kennt den Umweg nicht (nur bei Verzögerung) |
| **Einzelwirkung** | von den Kanten von P0 die k, deren Störung allein den Weg am meisten verlängert | kennt den Umweg je Kante einzeln, nicht das Zusammenspiel |
| **Wegteilmenge** | jede k-Teilmenge der Kanten von P0, mit dem Folger exakt bewertet | kennt die Reaktion exakt, aber nur für Kandidaten auf P0; **keine einfache Faustregel** |
| **gierig** | k-mal die Kante des aktuell kürzesten Weges, die die Weglänge am meisten verlängert; der Weg wird nach jedem Schritt neu bestimmt | rechnet die Reaktion Schritt für Schritt, mit Kandidaten auf dem aktuellen Weg |
| **gierig (Anfangsweg)** | wie gierig, aber die Kandidaten bleiben die Kanten von P0 | **Kontrolle**: trennt „Neuberechnung“ von „Kandidatenmenge“ |

4. **Der exakte Maßstab.** Eine **Verzweigung** auf den Kanten eines aktuell kürzesten Weges: Enthält die beste Menge keine Kante des aktuellen Weges, bleibt dieser Weg gleich lang. Sie ist der Nenner jedes Anteils;
   in den Tests prüft eine Aufzählung aller Kantenmengen mit einem zweiten Verfahren (Bellman-Ford) und eine Dualisierung als gemischt-ganzzahliges Programm sie nach.
5. **Das Maß.** **Anteil** = Zuwachs der Weglänge durch die Regel ÷ Zuwachs durch das Optimum (über die Instanzen einer Messzelle: Summe durch Summe). 1 heißt: die Regel findet das Optimum, 0: sie bewirkt nichts.
"""

GRENZEN_TABELLE = """
| Annahme | Was passiert, wenn sie verletzt ist | Wer setzt an |
|---|---|---|
| **Verzögerung als Hauptfall** | Bei der Entfernung gilt für k unterhalb des Kantenzusammenhangs λ fast dasselbe wie bei starker Verzögerung; bei k = λ geht es nur noch ums Trennen: Einzelwirkung und Wegteilmenge können bei λ = 2 nie trennen (Schnittargument); bei λ = 3 und 4 trennen sie in der Messreihe ebenfalls nie, das ist dort aber kein Satz. Die gierige Regel trennt in einem Teil der Instanzen (Experiment 5). | Experiment 5 |
| **Netze mit 40 bis 60 Kanten** (Gitter 8×8 mit 112 Kanten nur eingefroren) | Größere Netze, echte Karten und Millionen von Kanten sind nicht gemessen; der exakte Maßstab wächst dort stark. | — |
| **Ein Start-Ziel-Paar, k höchstens 4** | Mehrere Paare (Summe der Fahrzeiten) und größere Budgets sind nicht gemessen. | — |
| **Betweenness statisch und global** | Die adaptive, die auf Start und Ziel bezogene und die Knotenvariante der Betweenness sind nicht gemessen; „Betweenness ist nutzlos“ gilt nur für diese Regel. | — |
| **Der Folger kennt die Störung und reagiert exakt** | Ein Fahrzeug, das die Störung nicht kennt oder nicht umfährt, ist ein anderes Modell. | — |
| **Gleichstände nach Zufalls-Seed gebrochen** | Auf einer einzelnen Instanz schwankt das Ergebnis mancher Regeln mit dem Gleichstands-Seed; die Rangfolge der Messreihe nicht (Experiment 6). | Experiment 6 |
"""

ANNAHMEN = """
**Annahmen.** Ungerichtete Netze mit ganzzahligen Fahrzeiten, ein Start-Ziel-Paar, Fahrzeiten 1 bis 10 (Kostenspannweite als Regler nur in der eingefrorenen Messreihe von Experiment 6), Störung von höchstens k Kanten
mit k bis 4, der Folger fährt immer einen kürzesten Weg. Alle Netze und Daten sind erfunden. Der exakte Maßstab ist die Verzweigung auf den Kanten eines kürzesten Weges.

**Grenzen.** Die Aussagen gelten für die gemessenen Netzfamilien (Gitter 5×5, Hub-Netz mit 46 Kanten, Zufallsnetz 30/60, Gitter 5×5 mit Start und Ziel im Inneren, Gitter 8×8 eingefroren), die gemessenen Stärken
der Verzögerung und k bis 4. Die Familie ist ein Regler: Gepoolte Zahlen aus drei Familien verdecken, dass die Anteile je Familie weit auseinanderliegen (Experiment 1). Der Anteil nennt immer Zähler und Nenner;
das Weglängen-Verhältnis schönt (Experiment 4).

**Bekannte Probleme und Unsicherheiten.** Die Deutung „Parallelwege müssen gemeinsam getroffen werden“ ist nur am konstruierten Zwei-Wege-Netz (Experiment 3) gemessen, in den Zufallsnetzen nicht. Warum die gierige
Regel die Wegteilmenge übertrifft, zeigt nur die Kontrolle „gierig (Anfangsweg)“ auf diesen Netzfamilien; eine Ursache für andere Netze ist nicht gemessen. Rechenzeiten in der Cloud sind nicht gemessen. Die
Darstellung im Browser (Netz, Hover) ist nur mit dem automatischen Test der App geprüft, nicht mit echten Mausklicks. Der Exakt-Maßstab wurde an Zufallsnetzen mit einer Aufzählung aller Kantenmengen und mit einer
Dualisierung als gemischt-ganzzahliges Programm nachgeprüft; eine Prüfung an echten Straßennetzen gibt es nicht.
"""

MATHE_EINLEITUNG = r"""
**Lesehilfe.** Gegeben ist ein ungerichtetes Netz mit Fahrzeiten, ein Start, ein Ziel und ein Budget $k$. Die Formeln zeigen, was die Störung maximiert (das Bilevel-Problem), wie der exakte Maßstab als gemischt-ganzzahliges
Programm aussieht (nur im Test benutzt), wie der Anteil und die Betweenness definiert sind und warum die Verzweigung auf dem aktuellen Weg genügt.

| Symbol | Bedeutung |
|---|---|
| $G=(V,E)$, $s$, $t$ | ungerichtetes Netz, Start, Ziel |
| $c_e$, $d_e$ | Fahrzeit und Verzögerung der Kante $e$ |
| $k$ | Zahl der Kanten, die gestört werden dürfen |
| $X \subseteq E$ | die Störung, $\lvert X \rvert \le k$ |
| $L(X)$ | Länge eines kürzesten $s$-$t$-Weges nach der Störung $X$ |
| $L^*$ | größte Weglänge über alle Störungen (der exakte Maßstab) |
| $P_0$ | ein kürzester Weg ohne Störung |
| $A(R)$ | Anteil der Regel $R$ |
| $\sigma_{ab}$, $\sigma_{ab}(e)$ | Zahl der kürzesten $a$-$b$-Wege, und davon die durch $e$ |
| $\lambda$ | Kantenzusammenhang von $s$ und $t$ (kleinste Zahl von Kanten, die sie trennt) |
"""

MATHE = r"""
**Problem.** Die Weglänge nach einer Störung $X$ (Verzögerung) ist

$$L(X) = \min_{P}\ \sum_{e \in P} \bigl(c_e + d_e\,[e \in X]\bigr),$$

wobei $P$ alle $s$-$t$-Wege durchläuft. Der Angreifer wählt die Störung zuerst, das Fahrzeug den Weg danach (Bilevel, Nullsumme):

$$L^{*} = \max_{X \subseteq E,\ \lvert X \rvert \le k}\ L(X).$$

Bei der Entfernung fällt die Kante weg; die Weglänge ist unendlich, wenn $s$ und $t$ getrennt sind. Bei mehreren gleich kurzen Wegen ist $L(X)$ eindeutig, der gefahrene Weg nicht.

**Dualisierung (nur im Test).** Die untere Ebene ist ein kürzester Weg, ein lineares Programm. Mit Knotenpotenzialen $\pi_v$ und binären $x_e$ wird das Bilevel-Problem zu einem gemischt-ganzzahligen Programm;
die Verzögerung $d_e$ steht selbst im Modell, ein Big-M braucht diese Fassung nicht:

$$L^{*} = \max\ \pi_t \quad \text{u. d. N.}\quad \pi_v - \pi_u \le c_e + d_e x_e,\quad \pi_u - \pi_v \le c_e + d_e x_e\ \ (e = \{u,v\}),\quad \pi_s = 0,\quad \sum_{e} x_e \le k,\quad x_e \in \{0,1\}.$$

**Verzweigung (der Maßstab der App).** Ist $P$ ein kürzester Weg im aktuellen Netz und enthält eine weitere Störung $Y$ keine Kante von $P$, so bleibt $P$ gleich lang, und der kürzeste Weg ist danach nicht länger als vorher.
Eine Störung, die den Weg verlängert, enthält also mindestens eine Kante von $P$. Darum genügt es, auf den Kanten des aktuell kürzesten Weges zu verzweigen:
Jede Kante von $P$ ist ein Zweig, danach wird der Weg neu gerechnet, und Kanten früherer Zweige werden geschützt, damit keine Menge doppelt vorkommt.

**Der Anteil einer Regel $R$** über die Instanzen $i$ einer Messzelle (Zähler und Nenner sind Summen, nicht Mittel von Verhältnissen):

$$A(R) = \frac{\sum_{i} \bigl(L_i(X_i^{R}) - L_i(\emptyset)\bigr)}{\sum_{i} \bigl(L_i^{*} - L_i(\emptyset)\bigr)}.$$

Das **Weglängen-Verhältnis** $\sum_i L_i(X_i^{R}) / \sum_i L_i^{*}$ ist keine Kennzahl dieser Demo, sondern die Falle in Experiment 4: Es wird mit jedem Vorlauf vor dem Start größer, ohne dass die Regel besser wird.

**Betweenness.** Die Kantenbetweenness (ungerichtet, nach Fahrzeit gewichtet) ist

$$b(e) = \sum_{\{a,b\}\subseteq V,\ a \ne b} \frac{\sigma_{ab}(e)}{\sigma_{ab}}.$$

Die Demo rechnet sie mit einer eigenen Umsetzung des Brandes-Verfahrens (Kürzeste-Wege-Zählung mit Rückwärtsrechnung der Abhängigkeiten, ohne Bibliothek) und prüft sie im Test gegen eine Bibliothek und gegen exakte Brüche.

**Zwei Wege (Experiment 3).** Bei $p$ kantendisjunkten Wegen mit je zwei Kanten der Fahrzeit 5 und der Verzögerung 10 je Kante gilt für $k \le 2p$

$$L^{*}(k) = 10 + 10\left\lfloor \frac{k}{p} \right\rfloor,$$

denn ein Weg ist erst verlängert, wenn eine Kante auf jedem der $p$ Wege gestört ist. Die Wegteilmenge stört nur Kanten eines einzigen Weges und bleibt bei 10.

**Trennen (Experiment 5).** Für $k = \lambda$ ist das Optimum der Entfernung unendlich. Bei $\lambda = 2$ kreuzt ein einfacher $s$-$t$-Weg jeden Schnitt aus zwei Kanten ungerade oft, also genau einmal; höchstens eine Schnittkante
liegt auf $P_0$. Regeln, die nur Kanten von $P_0$ wählen (Einzelwirkung, Wegteilmenge), können bei $k = \lambda = 2$ das Netz daher nicht trennen.

**Literatur.** Die Weg-Interdiktion als Modell (Verlängern oder Entfernen von Kanten unter Budget, Dualisierung des Folgers, Zerlegungsverfahren): E. Israeli, R. K. Wood, „Shortest-path network interdiction“, Networks 40(2) (2002) 97–111
(aus der Literatur, Zusammenfassung gelesen, das Original nicht). Eine Studie, die den Abstand von Faustregeln zur exakten schlimmsten Störung auf Zufallsnetzen misst, wurde bei zwei Suchen nicht gefunden (kein Beleg für Neuheit); die Zahlen dieser Demo sind eigene Messungen.
"""
