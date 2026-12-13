"""Kantenbetweenness (ungerichtet, nach Fahrzeit gewichtet, nicht normiert) nach Brandes.

Betweenness einer Kante = Summe über alle Knotenpaare {a, b} (a ungleich b) des Anteils der kürzesten a-b-Wege, die durch die Kante laufen.
Die Regel „Betweenness“ stört die k Kanten mit dem größten Wert; sie wird einmal vor der Störung berechnet und passt sich der Störung nicht an
(statisch) und kennt weder Start noch Ziel (global). Die Knotenvariante der Betweenness gehört nicht zu dieser Demo."""

import heapq


def kantenbetweenness(netz):
    """Betweenness je Kante (Liste der Länge m, Gleitkomma). Kürzeste Wege nach Fahrzeit; Gleichstände zwischen Wegen zählen anteilig.

    Brandes: von jeder Quelle ein Dijkstra mit Wegzählung, dann Rückwärtsrechnung der Abhängigkeiten; die Summe über alle Quellen zählt jedes Paar zweimal."""
    n, m = netz.n, netz.m
    wert = [0.0] * m
    for quelle in range(n):
        dist = [None] * n
        anzahl = [0] * n
        vorgaenger = [[] for _ in range(n)]
        fertig = [False] * n
        reihenfolge = []
        dist[quelle] = 0
        anzahl[quelle] = 1
        heap = [(0, quelle)]
        while heap:
            d, v = heapq.heappop(heap)
            if fertig[v]:
                continue
            fertig[v] = True
            reihenfolge.append(v)
            for w, e in netz.adj[v]:
                nd = d + netz.kosten[e]
                if dist[w] is None or nd < dist[w]:
                    dist[w] = nd
                    anzahl[w] = anzahl[v]
                    vorgaenger[w] = [(v, e)]
                    heapq.heappush(heap, (nd, w))
                elif nd == dist[w]:
                    anzahl[w] += anzahl[v]
                    vorgaenger[w].append((v, e))
        abhaengig = [0.0] * n
        for w in reversed(reihenfolge):
            for v, e in vorgaenger[w]:
                beitrag = anzahl[v] / anzahl[w] * (1.0 + abhaengig[w])
                wert[e] += beitrag
                abhaengig[v] += beitrag
    return [x / 2.0 for x in wert]


def schluessel(netz):
    """Betweenness auf 9 Stellen gerundet: Rundungsrauschen darf keinen Gleichstand trennen (Gleichstände bleiben Gleichstände)."""
    return [round(x, 9) for x in kantenbetweenness(netz)]
