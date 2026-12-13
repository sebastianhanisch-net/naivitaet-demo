"""Orakel gegen die Definition: Der exakte Angreifer (Verzweigung) und die Betweenness gegen andere Rechenwege.

Orakel: (1) Aufzählung aller Kantenmengen mit Bellman-Ford (keine Prioritätswarteschlange), (2) die Dualisierung als gemischt-ganzzahliges Programm mit
`scipy.optimize.milp` (`mip_rel_gap=0`, Status 0 geprüft; Status 0 allein ist kein Beweis, darum steht die Aufzählung daneben), (3) `networkx` für die Betweenness,
(4) exakte Brüche für die Betweenness, (5) ein absichtlicher Fehler, den die Aufzählung finden muss. Der große Lauf (über 200 Zufallsinstanzen) lief im Scratch-Ordner
(Zahl im Bericht BAU-04.md); hier stehen 40 feste kleine Netze."""

import numpy as np
import pytest
from conftest import parallele_wege, zufallsnetz_klein
from test_algorithm import _bruch_betweenness

from nvt_angriff import aufzaehlung, optimum
from nvt_betweenness import kantenbetweenness
from nvt_rng import SplitMix64
from nvt_weg import BIG, INF, kuerzester_weg, unendlich_falls_getrennt

# ----------------------------------------------------------------------------------------------------------------------------- Verzweigung gegen Aufzählung


@pytest.mark.parametrize("entfernung", [False, True])
def test_verzweigung_gleich_aufzaehlung_auf_40_netzen(kleine_netze, entfernung):
    for netz, verz in kleine_netze:
        for k in (1, 2, 3):
            assert optimum(netz, verz, k, entfernung)[0] == aufzaehlung(netz, verz, k, entfernung)[0]


def test_die_optimale_menge_erreicht_den_wert(kleine_netze):
    from nvt_weg import laenge_unter
    for netz, verz in kleine_netze:
        wert, menge = optimum(netz, verz, 2)
        assert len(menge) <= 2 and laenge_unter(netz, verz, menge) == wert


# ----------------------------------------------------------------------------------------------------------------------------- MILP-Dualisierung

def _milp(netz, verz, k, zuschlag=None):
    """max pi_t unter pi_v - pi_u <= c_e + d_e x_e (beide Richtungen), pi_s = 0, Summe x <= k, x binär. zuschlag ersetzt d_e (Entfernung als großer Zuschlag)."""
    scipy_opt = pytest.importorskip("scipy.optimize")
    n, m = netz.n, netz.m
    nv = n + m
    c = np.zeros(nv)
    c[netz.t] = -1.0
    zeilen, ub = [], []
    for i, ((u, v), kost) in enumerate(zip(netz.kanten, netz.kosten)):
        dd = verz[i] if zuschlag is None else zuschlag
        for a, b in ((u, v), (v, u)):
            z = np.zeros(nv)
            z[b], z[a], z[n + i] = 1.0, -1.0, -dd
            zeilen.append(z)
            ub.append(kost)
    z = np.zeros(nv)
    z[n:] = 1.0
    zeilen.append(z)
    ub.append(k)
    hi = np.full(nv, 1e5)
    hi[n:] = 1.0
    hi[netz.s] = 0.0
    integ = np.zeros(nv)
    integ[n:] = 1
    res = scipy_opt.milp(c, constraints=scipy_opt.LinearConstraint(np.array(zeilen), -np.inf, np.array(ub)), bounds=scipy_opt.Bounds(np.zeros(nv), hi),
                         integrality=integ, options={"mip_rel_gap": 0.0})
    assert res.status == 0 and res.success, (res.status, res.message)      # Status 0 allein ist kein Beweis: die Aufzählung steht daneben
    assert res.x is not None
    return int(round(-res.fun))


def test_milp_dualisierung_gleich_aufzaehlung(kleine_netze):
    for netz, verz in kleine_netze[:12]:
        for k in (1, 2, 3):
            assert _milp(netz, verz, k) == aufzaehlung(netz, verz, k)[0] == optimum(netz, verz, k)[0]


def test_milp_am_zwei_wege_netz_von_hand(zwei_wege):
    netz, verz = zwei_wege
    assert [_milp(netz, verz, k) for k in (1, 2, 3, 4)] == [10, 20, 20, 30]


def test_milp_entfernung_mit_zuschlag_zu_klein_gibt_falsche_werte_gross_stimmt():
    netz, verz = parallele_wege([(5, 5), (6, 6), (7, 8), (10, 10)], 1)
    assert _milp(netz, verz, 1, zuschlag=1) == 11                  # zu kleiner Zuschlag: 11 statt 12 (Falle, der die Verzögerungsfassung nicht unterliegt)
    assert _milp(netz, verz, 1, zuschlag=1000) == 12 and _milp(netz, verz, 3, zuschlag=1000) == 20
    assert _milp(netz, verz, 4, zuschlag=1000) == 1010             # 1010 >= Zuschlag heißt: getrennt


# ----------------------------------------------------------------------------------------------------------------------------- Betweenness

def test_betweenness_gegen_networkx(kleine_netze):
    nx = pytest.importorskip("networkx")
    for netz, _ in kleine_netze:
        g = nx.Graph()
        g.add_nodes_from(range(netz.n))
        for (u, v), c in zip(netz.kanten, netz.kosten):
            g.add_edge(u, v, weight=c)
        ref = nx.edge_betweenness_centrality(g, weight="weight", normalized=False)
        mein = kantenbetweenness(netz)
        for i, (u, v) in enumerate(netz.kanten):
            assert abs(mein[i] - ref.get((u, v), ref.get((v, u)))) < 1e-9


def test_betweenness_gegen_exakte_brueche(kleine_netze):
    for netz, _ in kleine_netze[:15]:
        exakt = _bruch_betweenness(netz)
        mein = kantenbetweenness(netz)
        for e, m in zip(exakt, mein):
            assert abs(float(e) - m) < 1e-9


# ----------------------------------------------------------------------------------------------------------------------------- absichtlicher Fehler

def _optimum_fehlerhaft(netz, verz, k):
    """Verzweigung mit dem Fehler „Kante doppelt verzögern“: der Zuschlag wird addiert, ohne zu prüfen, ob die Kante schon gestört ist (und ohne Schutz früherer Zweige)."""
    beste = [-1]
    extra = [0] * netz.m

    def rek(tiefe):
        laenge, weg = kuerzester_weg(netz, extra)
        beste[0] = max(beste[0], unendlich_falls_getrennt(laenge))
        if tiefe == k:
            return
        for e in weg:
            extra[e] += verz[e]
            rek(tiefe + 1)
            extra[e] -= verz[e]

    rek(0)
    return beste[0]


def test_die_aufzaehlung_findet_den_absichtlichen_fehler():
    falsch = 0
    netze = [zufallsnetz_klein(SplitMix64(900 + i), 7, 11, 10, 10, 40) for i in range(30)]
    for netz, verz in netze:
        falsch += int(_optimum_fehlerhaft(netz, verz, 2) != aufzaehlung(netz, verz, 2)[0])
    assert falsch >= 1
    assert all(optimum(n, v, 2)[0] == aufzaehlung(n, v, 2)[0] for n, v in netze[:10])      # die richtige Fassung besteht dieselbe Prüfung


def test_wegteilmenge_als_exakt_gelesen_faellt_am_zwei_wege_netz_durch(zwei_wege):
    from nvt_regeln import kontext, regel_b2
    netz, verz = zwei_wege
    assert regel_b2(kontext(netz, verz, False, 1, 0), 2).laenge != aufzaehlung(netz, verz, 2)[0]     # 10 gegen 20


def test_big_ist_groesser_als_jede_weglaenge_der_famlien():
    import nvt_netz as N
    for f in N.FAMILIEN_LIVE:
        netz = N.instanz(f, 3).netz
        assert sum(netz.kosten) + 4 * 10 * netz.m < BIG
    assert INF > BIG
