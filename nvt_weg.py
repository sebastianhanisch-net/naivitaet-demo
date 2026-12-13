"""Kürzeste Wege: Dijkstra mit Gleichstandsbrechung nach Zufalls-Seed, Weglänge unter einer Störung, Zahl der kürzesten Wege.

Eine Störung trifft Kanten: bei der Verzögerung kommt d_e zur Fahrzeit dazu, bei der Entfernung ein Zuschlag BIG (die Kante fällt weg).
Ist die Länge dann mindestens BIG, sind Start und Ziel getrennt (unendlich). Die Zähleinheit „Läufe“ ist ein Dijkstra-Lauf (Zaehler)."""

import heapq

from nvt_rng import SplitMix64

BIG = 1_000_000
INF = float("inf")
_SKALA = 1000   # Gleichstandsstörung: Fahrzeit mal 1000 plus eine ganze Zahl 0..9 je Kante (Summe bleibt unter 1000, die Länge ändert sich nicht)


class Zaehler:
    """Zählt Dijkstra-Läufe (die Zähleinheit „Läufe“ der Demo); kein anderer Zustand."""

    def __init__(self):
        self.n = 0


def unendlich_falls_getrennt(laenge):
    return INF if laenge >= BIG else laenge


def kuerzester_weg(netz, extra, stoerung=None, zaehler=None):
    """Länge und Kantenliste eines kürzesten s-t-Weges bei Fahrzeit cost + extra je Kante.

    stoerung: ganze Zahlen 0..9 je Kante; sie entscheiden zwischen gleich langen Wegen (Gleichstandsbrechung), ohne die Länge zu ändern.
    Ohne stoerung entscheidet die Kantenreihenfolge, das nutzen nur Aufrufe, die den Wert und nicht den Weg brauchen. Länge >= BIG: getrennt."""
    if zaehler is not None:
        zaehler.n += 1
    skala = _SKALA if stoerung is not None else 1
    dist = [INF] * netz.n
    vor = [-1] * netz.n
    dist[netz.s] = 0
    heap = [(0, netz.s)]
    kosten = netz.kosten
    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            continue
        if u == netz.t:
            break
        for v, e in netz.adj[u]:
            nd = d + (kosten[e] + extra[e]) * skala + (stoerung[e] if stoerung is not None else 0)
            if nd < dist[v]:
                dist[v] = nd
                vor[v] = e
                heapq.heappush(heap, (nd, v))
    weg = []
    x = netz.t
    while x != netz.s:
        e = vor[x]
        weg.append(e)
        a, b = netz.kanten[e]
        x = a if b == x else b
    weg.reverse()
    return dist[netz.t] // skala, weg


def extra_der_menge(netz, verz, kanten, entfernung=False):
    """Zuschlag je Kante, wenn die Kanten der Menge gestört werden."""
    extra = [0] * netz.m
    for e in kanten:
        extra[e] = BIG if entfernung else verz[e]
    return extra


def laenge_unter(netz, verz, kanten, entfernung=False, zaehler=None):
    """Länge des kürzesten Weges, wenn die Kanten gestört sind; INF, wenn Start und Ziel getrennt sind."""
    return unendlich_falls_getrennt(kuerzester_weg(netz, extra_der_menge(netz, verz, kanten, entfernung), None, zaehler)[0])


def stoerung_zu_seed(netz, seed, t):
    """Gleichstands-Seed t (0, 1, 2, ...): ganze Zahlen 0..9 je Kante für kuerzester_weg. Gleiche (seed, t) geben dieselbe Störung."""
    r = SplitMix64(seed + 31337 * (t + 1))
    return [r.below(10) for _ in range(netz.m)]


def zahl_kuerzester_wege(netz):
    """Zahl der kürzesten s-t-Wege im unversehrten Netz (zählt Wege, nicht Kantenmengen)."""
    dist = [INF] * netz.n
    dist[netz.s] = 0
    heap = [(0, netz.s)]
    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            continue
        for v, e in netz.adj[u]:
            if d + netz.kosten[e] < dist[v]:
                dist[v] = d + netz.kosten[e]
                heapq.heappush(heap, (dist[v], v))
    zahl = [0] * netz.n
    zahl[netz.s] = 1
    for u in sorted(range(netz.n), key=lambda i: dist[i]):
        for v, e in netz.adj[u]:
            if dist[u] + netz.kosten[e] == dist[v]:
                zahl[v] += zahl[u]
    return zahl[netz.t]
