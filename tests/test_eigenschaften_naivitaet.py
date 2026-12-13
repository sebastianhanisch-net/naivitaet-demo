"""Eigenschaften, die für jede Instanz gelten müssen (an den vier Netzfamilien, feste Zufalls-Seeds)."""

import pytest

import nvt_algorithm as A
import nvt_evaluation as E
import nvt_netz as N
from nvt_angriff import optimum
from nvt_netz import Netz
from nvt_weg import INF, stoerung_zu_seed

SEEDS = range(12)
FAM = N.FAMILIEN_LIVE


def _bewerte(familie, seed, variante, ks=(1, 2, 3, 4), ts=(0,)):
    ins = N.instanz(familie, seed)
    return ins, A.bewerte_instanz(ins.netz, ins.verzoegerung(variante), variante == "entfernung", seed, ks, ts)


@pytest.mark.parametrize("variante", ["mild", "stark", "entfernung"])
def test_keine_regel_ueber_dem_optimum_und_keine_unter_der_laenge_ohne_stoerung(variante):
    for f in FAM:
        for seed in SEEDS:
            _, e = _bewerte(f, seed, variante)
            for k in (1, 2, 3, 4):
                opt = e["opt"][k][0]
                for regel, w in e["regeln"][0][k].items():
                    laengen = w if regel == "d" else [w.laenge]
                    for x in laengen:
                        assert e["L0"] <= x <= opt, (f, seed, variante, k, regel)


@pytest.mark.parametrize("variante", ["mild", "stark", "entfernung"])
def test_optimum_ist_monoton_in_k_und_anteil_liegt_in_null_bis_eins(variante):
    for f in FAM:
        for seed in SEEDS:
            ins, e = _bewerte(f, seed, variante)
            opts = [e["opt"][k][0] for k in (1, 2, 3, 4)]
            assert opts == sorted(opts) and opts[0] >= e["L0"]
            for k in (1, 2, 3, 4):
                for regel, w in e["regeln"][0][k].items():
                    if regel == "d" or e["opt"][k][0] in (INF, e["L0"]):
                        continue
                    a = E.anteil_der_instanz(w.laenge, e["L0"], e["opt"][k][0])
                    assert 0 <= a <= 1, (f, seed, variante, k, regel)


@pytest.mark.parametrize("variante", ["mild", "stark", "entfernung"])
def test_bei_k_1_treffen_einzelwirkung_wegteilmenge_gierig_das_optimum(variante):
    for f in FAM:
        for seed in SEEDS:
            _, e = _bewerte(f, seed, variante, ks=(1,))
            opt = e["opt"][1][0]
            for regel in ("v", "b2", "g", "g0"):
                assert e["regeln"][0][1][regel].laenge == opt, (f, seed, regel)


@pytest.mark.parametrize("variante", ["mild", "stark"])
def test_weg_mit_hoechstens_k_kanten_dann_gleiche_laenge_nach_b1_und_b2(variante):
    gesehen = 0
    for f in FAM:
        for seed in SEEDS:
            _, e = _bewerte(f, seed, variante)
            for k in (1, 2, 3, 4):
                if e["wl"] <= k:
                    gesehen += 1
                    assert e["regeln"][0][k]["b1"].laenge == e["regeln"][0][k]["b2"].laenge
    assert gesehen > 0


def test_wert_des_optimums_haengt_nicht_am_gleichstands_seed():
    for f in FAM:
        for seed in range(6):
            ins = N.instanz(f, seed)
            verz = ins.verzoegerung("mild")
            werte = {optimum(ins.netz, verz, 3, False, stoerung_zu_seed(ins.netz, seed, t))[0] for t in range(6)}
            assert len(werte) == 1, (f, seed)


def test_wert_des_optimums_und_der_wegteilmenge_haengen_nicht_an_der_kantenreihenfolge():
    """Die Kanten eines Netzes in anderer Reihenfolge: gleiche Länge ohne Störung, gleiches Optimum, gleiche beste Teilmenge (Werte, nicht Mengen)."""
    from nvt_regeln import kontext, regel_b2
    for f in ("gitter", "hub", "zufall"):
        for seed in range(4):
            ins = N.instanz(f, seed)
            netz, verz = ins.netz, ins.verzoegerung("mild")
            perm = list(range(netz.m))[::-1]
            netz2 = Netz(netz.n, [netz.kanten[i] for i in perm], [netz.kosten[i] for i in perm], netz.s, netz.t, netz.name)
            verz2 = tuple(verz[i] for i in perm)
            c1, c2 = kontext(netz, verz, False, seed, 0), kontext(netz2, verz2, False, seed, 0)
            assert c1.L0 == c2.L0
            for k in (2, 3):
                assert optimum(netz, verz, k)[0] == optimum(netz2, verz2, k)[0]
                assert regel_b2(c1, k).laenge == regel_b2(c2, k).laenge


def test_jede_regel_der_treppe_unterscheidet_sich_irgendwo_von_der_naechsten():
    """Zweig-Test: Jede Regel zählt, jeder Schritt der Treppe ändert in einigen Instanzen die Weglänge (an den eingefrorenen Messreihen)."""
    import nvt_auswertung as W
    r = E.raster(None, "mild")
    for k in (2, 3, 4):
        for a, b in (("c", "b1"), ("b1", "v"), ("v", "b2"), ("b2", "g"), ("g0", "g"), ("v", "g0")):
            assert any(x != y for z in r.zellen for x, y in zip(W.spalte(z, k, a), W.spalte(z, k, b))), (k, a, b)


def test_auswahl_ist_deterministisch_fuer_gleiche_eingabe():
    ins = N.instanz("gitter", 3)
    verz = ins.verzoegerung("mild")
    a = A.bewerte_instanz(ins.netz, verz, False, 3, (3,), (0,))
    b = A.bewerte_instanz(ins.netz, verz, False, 3, (3,), (0,))
    assert a["opt"] == b["opt"] and {r: w.kanten for r, w in a["regeln"][0][3].items() if r != "d"} == {r: w.kanten for r, w in b["regeln"][0][3].items() if r != "d"}


def test_kantenzusammenhang_zwei_und_k_zwei_trennen_einzelwirkung_und_wegteilmenge_nie():
    """Der Satz aus dem Schnittargument, auf frischen Instanzen (nicht nur an der Messreihe): λ = 2, k = 2."""
    gesehen = 0
    for f in ("hub", "zufall"):
        for seed in range(60):
            ins = N.instanz(f, seed)
            if N.kantenzusammenhang(ins.netz) != 2:
                continue
            gesehen += 1
            e = A.bewerte_instanz(ins.netz, ins.verzoegerung("entfernung"), True, seed, (2,), (0, 1))
            assert e["opt"][2][0] == INF
            for t in (0, 1):
                assert e["regeln"][t][2]["v"].laenge < INF and e["regeln"][t][2]["b2"].laenge < INF
    assert gesehen >= 10
