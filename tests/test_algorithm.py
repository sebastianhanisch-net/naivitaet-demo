"""Handbeispiele H1 bis H6 (von Hand gerechnet) und die Einheiten des Kerns an kleinen Netzen (DEMO-PLAYBOOK §1b)."""

import itertools
from fractions import Fraction
from math import comb

import pytest
from conftest import netz_aus, parallele_wege

import nvt_experimente as X
from nvt_angriff import aufzaehlung, laenge_bellman_ford, optimum
from nvt_betweenness import kantenbetweenness, schluessel
from nvt_regeln import kontext, regel_b1, regel_b2, regel_c, regel_g, regel_v
from nvt_weg import INF, extra_der_menge, kuerzester_weg, laenge_unter, zahl_kuerzester_wege

# ----------------------------------------------------------------------------------------------------------------------------- Weg


def test_kuerzester_weg_von_hand():
    netz, _ = netz_aus([(0, 1, 2, 0), (1, 2, 2, 0), (0, 2, 5, 0)], 0, 2)
    assert kuerzester_weg(netz, [0, 0, 0])[0] == 4
    assert kuerzester_weg(netz, [0, 3, 0])[0] == 5            # die Kante 1-2 um 3 verzögert: die direkte Kante gewinnt
    assert sorted(kuerzester_weg(netz, [0, 0, 0])[1]) == [0, 1]


def test_getrennt_ist_unendlich():
    netz, verz = netz_aus([(0, 1, 1, 5), (1, 2, 1, 5)], 0, 2)
    assert laenge_unter(netz, verz, [0], entfernung=True) == INF
    assert laenge_unter(netz, verz, [0], entfernung=False) == 7


def test_zahl_kuerzester_wege():
    netz, _ = parallele_wege([(5, 5), (5, 5), (3, 7), (4, 7)], 1)
    assert zahl_kuerzester_wege(netz) == 3         # drei Wege der Länge 10, der vierte ist länger


def test_gleichstands_seed_aendert_die_laenge_nie(raute):
    netz, verz = raute
    for t in range(6):
        assert kontext(netz, verz, False, 7, t).L0 == 3


# ----------------------------------------------------------------------------------------------------------------------------- H2: zwei Wege

@pytest.mark.parametrize("p", [2, 3])
def test_h2_optimum_formel_und_wegteilmenge_bleibt_bei_10(p):
    netz, verz = parallele_wege([(5, 5)] * p, 10)
    ctx = kontext(netz, verz, False, 1, 0)
    assert ctx.L0 == 10
    for k in range(1, 2 * p + 1):
        assert optimum(netz, verz, k)[0] == 10 + 10 * (k // p) == aufzaehlung(netz, verz, k)[0]
        assert regel_b2(ctx, k).laenge == 10


def test_h2_einzelwirkung_und_gierig_bei_zwei_wegen(zwei_wege):
    netz, verz = zwei_wege
    ctx = kontext(netz, verz, False, 1, 0)
    assert regel_v(ctx, 2).laenge == 10            # alle Einzelwirkungen sind 0: v nimmt zwei Kanten desselben Weges
    assert regel_g(ctx, 2).laenge == 20            # gierig erreicht das Optimum
    anteil_b2 = Fraction(regel_b2(ctx, 2).laenge - 10, optimum(netz, verz, 2)[0] - 10)
    assert anteil_b2 == 0


def test_h2_experiment_zeilen_stimmen_mit_der_formel():
    for p in (2, 3, 4):
        for z in X.zwei_wege_zeilen(p):
            assert z["opt"] == z["aufz"] == z["formel"]
            assert z["b2"] == z["L0"] == 10


# ----------------------------------------------------------------------------------------------------------------------------- H3: Raute

def test_h3_raute_einzelstoerungen_und_optimum(raute):
    netz, verz = raute
    ctx = kontext(netz, verz, False, 1, 0)
    assert ctx.L0 == 3 and sorted(ctx.weg0) == [0, 1, 2]
    einzel = {e: laenge_unter(netz, verz, [e]) for e in range(netz.m)}
    assert (einzel[0], einzel[1], einzel[2]) == (7, 4, 9)
    assert all(einzel[e] == 3 for e in range(3, 8))
    assert optimum(netz, verz, 1) == (9, (2,)) == aufzaehlung(netz, verz, 1)


def test_h3_groesste_verzoegerung_waehlt_die_falsche_kante(raute):
    netz, verz = raute
    ctx = kontext(netz, verz, False, 1, 0)
    b1 = regel_b1(ctx, 1)
    assert b1.kanten == (1,) and b1.laenge == 4
    assert Fraction(b1.laenge - 3, 9 - 3) == Fraction(1, 6)
    assert regel_v(ctx, 1).laenge == 9 and regel_g(ctx, 1).laenge == 9 and regel_b2(ctx, 1).laenge == 9


def test_h3_vorlauf_aendert_den_anteil_nicht_das_verhaeltnis_schon():
    z0, z50 = X.falle_zeile(0), X.falle_zeile(50)
    assert (z0["L0"], z0["b1"], z0["opt"]) == (3, 4, 9)
    assert (z50["L0"], z50["b1"], z50["opt"]) == (53, 54, 59)
    assert Fraction(z0["b1"] - z0["L0"], z0["opt"] - z0["L0"]) == Fraction(z50["b1"] - z50["L0"], z50["opt"] - z50["L0"]) == Fraction(1, 6)
    assert round(z50["verhaeltnis"], 3) == 0.915 and round(z0["verhaeltnis"], 3) == 0.444


def test_h3_die_ganze_falle_ueber_alle_vorlaeufe():
    zeilen = [X.falle_zeile(v) for v in range(0, 51)]
    assert {round(z["anteil"], 12) for z in zeilen} == {round(1 / 6, 12)}
    verh = [z["verhaeltnis"] for z in zeilen]
    assert verh == sorted(verh) and verh[-1] > 0.9


# ----------------------------------------------------------------------------------------------------------------------------- H4: Entfernung

VIER_WEGE = [(5, 5), (6, 6), (7, 8), (10, 10)]


def test_h4_entfernung_optima_und_anteile():
    netz, verz = parallele_wege(VIER_WEGE, 0)
    ctx = kontext(netz, verz, True, 1, 0)
    assert ctx.L0 == 10
    erwartet = {1: 12, 2: 15, 3: 20, 4: INF}
    for k, soll in erwartet.items():
        assert optimum(netz, verz, k, True)[0] == soll == aufzaehlung(netz, verz, k, True)[0]
        assert regel_b2(ctx, k).laenge == 12
        assert regel_g(ctx, k).laenge == soll
    assert Fraction(12 - 10, 15 - 10) == Fraction(2, 5) and Fraction(12 - 10, 20 - 10) == Fraction(1, 5)


def test_h4_drei_entfernte_kanten_trennen_vier_wege_nicht():
    netz, verz = parallele_wege(VIER_WEGE, 0)
    assert all(laenge_unter(netz, verz, X_, True) < INF for X_ in itertools.combinations(range(netz.m), 3))
    assert any(laenge_unter(netz, verz, X_, True) == INF for X_ in itertools.combinations(range(netz.m), 4))


# ----------------------------------------------------------------------------------------------------------------------------- H5: Betweenness

def _bruch_betweenness(netz):
    """Kantenbetweenness mit exakten Brüchen: Summe über Knotenpaare des Anteils kürzester Wege durch die Kante (Floyd-Warshall und Zählung der Wege)."""
    n = netz.n
    dist = [[INF] * n for _ in range(n)]
    for i in range(n):
        dist[i][i] = 0
    for (u, v), c in zip(netz.kanten, netz.kosten):
        dist[u][v] = min(dist[u][v], c)
        dist[v][u] = min(dist[v][u], c)
    for k in range(n):
        for i in range(n):
            for j in range(n):
                if dist[i][k] + dist[k][j] < dist[i][j]:
                    dist[i][j] = dist[i][k] + dist[k][j]
    sigma = [[0] * n for _ in range(n)]
    for a in range(n):
        sigma[a][a] = 1
        for v in sorted(range(n), key=lambda x: dist[a][x]):
            for u, e in netz.adj[v]:
                if u != v and dist[a][u] + netz.kosten[e] == dist[a][v]:
                    sigma[a][v] += sigma[a][u]
    bc = [Fraction(0)] * netz.m
    for a in range(n):
        for b in range(a + 1, n):
            for i, ((u, v), c) in enumerate(zip(netz.kanten, netz.kosten)):
                durch = 0
                if dist[a][u] + c + dist[v][b] == dist[a][b]:
                    durch += sigma[a][u] * sigma[v][b]
                if dist[a][v] + c + dist[u][b] == dist[a][b]:
                    durch += sigma[a][v] * sigma[u][b]
                if durch:
                    bc[i] += Fraction(durch, sigma[a][b])
    return bc


def test_h5_viererzyklus_jede_kante_betweenness_2():
    netz, _ = netz_aus([(0, 1, 1, 1), (1, 2, 1, 1), (2, 3, 1, 1), (3, 0, 1, 1)], 0, 2)
    assert _bruch_betweenness(netz) == [Fraction(2)] * 4
    assert all(abs(x - 2) < 1e-12 for x in kantenbetweenness(netz))


def test_h5_weg_betweenness_3_4_3():
    netz, _ = netz_aus([(0, 1, 1, 1), (1, 2, 1, 1), (2, 3, 1, 1)], 0, 3)
    assert _bruch_betweenness(netz) == [Fraction(3), Fraction(4), Fraction(3)]
    assert [round(x, 9) for x in kantenbetweenness(netz)] == [3, 4, 3]


def test_h5_gleichstand_an_der_auswahlgrenze_nicht_zaehlung_gleicher_paare():
    zyklus, verz = netz_aus([(0, 1, 1, 1), (1, 2, 1, 1), (2, 3, 1, 1), (3, 0, 1, 1)], 0, 2)
    ctx = kontext(zyklus, verz, False, 1, 0)
    assert [regel_c(ctx, k).tie for k in (1, 2, 3, 4)] == [True, True, True, False]
    assert sum(1 for i in range(4) for j in range(i + 1, 4) if schluessel(zyklus)[i] == schluessel(zyklus)[j]) == 6   # 6 von 6 Kantenpaaren gleich
    weg, vw = netz_aus([(0, 1, 1, 1), (1, 2, 1, 1), (2, 3, 1, 1)], 0, 3)
    cw = kontext(weg, vw, False, 1, 0)
    assert [regel_c(cw, k).tie for k in (1, 2, 3)] == [False, True, False]


def test_h5_betweenness_waehlt_die_mittlere_wegkante():
    weg, vw = netz_aus([(0, 1, 1, 1), (1, 2, 1, 1), (2, 3, 1, 1)], 0, 3)
    assert regel_c(kontext(weg, vw, False, 1, 0), 1).kanten == (1,)


# ----------------------------------------------------------------------------------------------------------------------------- H6: Zählungen

def test_h6_zaehlungen_der_laeufe():
    assert comb(8, 4) == 70 and comb(14, 4) == 1001 and comb(14, 2) == 91
    kette, vk = netz_aus([(i, i + 1, 1, 5) for i in range(8)], 0, 8)
    ctx = kontext(kette, vk, False, 1, 0)
    assert len(ctx.weg0) == 8
    assert regel_b2(ctx, 4).laeufe == 1 + 70        # ein Lauf je Teilmenge, dazu der Lauf für den Anfangsweg
    assert regel_v(ctx, 3).laeufe == 1 + 8          # ein Lauf je Kante des Anfangswegs
    assert regel_b1(ctx, 3).laeufe == 1
    assert regel_c(ctx, 3).laeufe is None and regel_c(ctx, 3).quellen == kette.n


def test_h6_hub_beispiel_weg_mit_hoechstens_k_kanten_b1_gleich_b2():
    hub, vh = netz_aus([(0, 1, 1, 5), (1, 2, 1, 7), (2, 3, 1, 3), (0, 4, 4, 1), (4, 3, 4, 1)], 0, 3)
    ctx = kontext(hub, vh, False, 1, 0)
    assert len(ctx.weg0) == 3
    assert regel_b1(ctx, 3).laenge == regel_b2(ctx, 3).laenge
    assert set(regel_b1(ctx, 3).kanten) == set(regel_b2(ctx, 3).kanten) == set(regel_v(ctx, 3).kanten)
    assert comb(3, 3) == 1 and comb(3, 2) == 3


# ----------------------------------------------------------------------------------------------------------------------------- Einheiten

def test_extra_der_menge_verzoegerung_und_entfernung(raute):
    netz, verz = raute
    assert extra_der_menge(netz, verz, [1, 2], False)[1] == 10 and extra_der_menge(netz, verz, [1, 2], False)[2] == 6
    assert extra_der_menge(netz, verz, [1], True)[1] >= 10**6


def test_bellman_ford_und_dijkstra_stimmen_ueberein(kleine_netze):
    for netz, verz in kleine_netze:
        for X_ in ([], [0], [0, 3], [1, 2, 5]):
            for ent in (False, True):
                assert laenge_unter(netz, verz, X_, ent) == laenge_bellman_ford(netz, verz, X_, ent)


def test_optimum_ist_monoton_in_k(kleine_netze):
    for netz, verz in kleine_netze[:20]:
        werte = [optimum(netz, verz, k)[0] for k in range(0, 5)]
        assert werte == sorted(werte)
