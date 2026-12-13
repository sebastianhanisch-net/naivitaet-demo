"""Der exakte Angreifer (englisch interdictor): die Störung von höchstens k Kanten, die den kürzesten s-t-Weg am meisten verlängert.

Verzweigung: Enthält die beste Menge keine Kante des aktuell kürzesten Weges, bleibt dieser Weg gleich lang. Also lohnt es, nur Kanten des
aktuell kürzesten Weges zu stören, und jede Kante dieses Weges ist ein Zweig: Zweig e stört e, rechnet den Weg neu und verzweigt weiter;
nach dem Zweig e darf kein späterer Zweig e noch einmal stören (geschützte Kanten). Gezählt wird in Dijkstra-Läufen.

Dieselbe Verzweigung dient als Maßstab (Nenner des Anteils); die Zeilenerzeugung und die Dualisierung gehören zu einem anderen Stück der Reihe.
Die Aufzählung aller Kantenmengen mit einem zweiten Verfahren (Bellman-Ford) prüft die Verzweigung und zeigt sie am Zwei-Wege-Netz."""

import itertools

from nvt_weg import BIG, INF, kuerzester_weg, unendlich_falls_getrennt


def optimum(netz, verz, k, entfernung=False, stoerung=None, zaehler=None):
    """Größte Weglänge nach einer Störung von höchstens k Kanten und eine Kantenmenge, die sie erreicht (bei Gleichstand eine von mehreren).

    Rückgabe (Länge, Menge). Länge INF, wenn die Menge Start und Ziel trennt (Entfernung)."""
    beste = [-1, ()]
    extra = [0] * netz.m
    gewaehlt = []

    def rekursion(tiefe, geschuetzt):
        laenge, weg = kuerzester_weg(netz, extra, stoerung, zaehler)
        wert = unendlich_falls_getrennt(laenge)
        if wert > beste[0]:
            beste[0], beste[1] = wert, tuple(gewaehlt)
        if tiefe == k or wert == INF:
            return
        geschuetzt = set(geschuetzt)
        for e in weg:
            if e in geschuetzt or extra[e] != 0:
                continue
            extra[e] = BIG if entfernung else verz[e]
            gewaehlt.append(e)
            rekursion(tiefe + 1, geschuetzt)
            gewaehlt.pop()
            extra[e] = 0
            geschuetzt.add(e)

    rekursion(0, frozenset())
    return beste[0], beste[1]


def laenge_bellman_ford(netz, verz, kanten, entfernung=False):
    """Zweites Verfahren für die Weglänge: Bellman-Ford über die Kantenliste, ohne Prioritätswarteschlange (Prüfer der Aufzählung)."""
    gestoert = set(kanten)
    dist = [INF] * netz.n
    dist[netz.s] = 0
    for _ in range(netz.n):
        geaendert = False
        for i, (u, v) in enumerate(netz.kanten):
            if i in gestoert and entfernung:
                continue
            w = netz.kosten[i] + (verz[i] if i in gestoert else 0)
            if dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                geaendert = True
            if dist[v] + w < dist[u]:
                dist[u] = dist[v] + w
                geaendert = True
        if not geaendert:
            break
    return dist[netz.t]


def aufzaehlung(netz, verz, k, entfernung=False):
    """Vollaufzählung aller Kantenmengen mit höchstens k Kanten, Weglänge mit Bellman-Ford. Nur für kleine Netze (C(m, k) Mengen).

    Rückgabe (Länge, eine beste Menge); Länge INF, wenn eine Menge trennt."""
    beste, menge = -1, ()
    for groesse in range(min(k, netz.m) + 1):
        for kanten in itertools.combinations(range(netz.m), groesse):
            wert = laenge_bellman_ford(netz, verz, kanten, entfernung)
            if wert > beste:
                beste, menge = wert, kanten
    return beste, menge
