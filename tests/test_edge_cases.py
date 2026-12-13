"""Randfälle: k = 0, k größer als die Kantenzahl, Start gleich Ziel, kürzerer Weg als k, Brücke, Kantenzusammenhang, Permalink-Werte."""

import os
from pathlib import Path

import pytest
from conftest import netz_aus, parallele_wege
from streamlit.testing.v1 import AppTest

import nvt_netz as N
from nvt_angriff import aufzaehlung, optimum
from nvt_regeln import kontext, regel_b1, regel_b2, regel_c, regel_d, regel_g, regel_v
from nvt_weg import INF

APP = str(Path(__file__).resolve().parent.parent / "app.py")
TIMEOUT = int(os.environ.get("APPTEST_TIMEOUT", "300"))


def test_k_0_aendert_nichts(raute):
    netz, verz = raute
    ctx = kontext(netz, verz, False, 1, 0)
    assert optimum(netz, verz, 0) == (3, ())
    for regel in (regel_b1, regel_v, regel_b2, regel_c, regel_g):
        assert regel(ctx, 0).laenge == 3 and regel(ctx, 0).kanten == ()
    assert regel_d(ctx, 0) == [3] * 20


def test_k_groesser_als_die_kantenzahl_ist_die_groesste_menge(raute):
    netz, verz = raute
    wert = optimum(netz, verz, 100)[0]
    assert wert == aufzaehlung(netz, verz, 100)[0]
    assert wert >= optimum(netz, verz, 4)[0]


def test_start_gleich_ziel_hat_laenge_0_und_kein_optimum_darueber():
    netz, verz = netz_aus([(0, 1, 2, 3), (1, 2, 2, 3)], 1, 1)
    assert optimum(netz, verz, 2) == (0, ())
    ctx = kontext(netz, verz, False, 1, 0)
    assert ctx.L0 == 0 and ctx.weg0 == []
    assert regel_b2(ctx, 2).laenge == 0 and regel_g(ctx, 2).laenge == 0 and regel_v(ctx, 2).laenge == 0


def test_weg_kuerzer_als_k_b2_nimmt_alle_wegkanten(raute):
    netz, verz = raute
    ctx = kontext(netz, verz, False, 1, 0)
    assert len(ctx.weg0) == 3
    w = regel_b2(ctx, 4)
    assert sorted(w.kanten) == sorted(ctx.weg0)


def test_bruecke_bei_entfernung_trennt_mit_k_1():
    netz, verz = netz_aus([(0, 1, 1, 1), (1, 2, 1, 1)], 0, 2)
    assert optimum(netz, verz, 1, True)[0] == INF
    ctx = kontext(netz, verz, True, 1, 0)
    for regel in (regel_v, regel_b2, regel_g, regel_c):
        assert regel(ctx, 1).laenge == INF


def test_kantenzusammenhang_von_hand():
    zyklus, _ = netz_aus([(0, 1, 1, 1), (1, 2, 1, 1), (2, 3, 1, 1), (3, 0, 1, 1)], 0, 2)
    assert N.kantenzusammenhang(zyklus) == 2
    kette, _ = netz_aus([(0, 1, 1, 1), (1, 2, 1, 1)], 0, 2)
    assert N.kantenzusammenhang(kette) == 1
    vier, _ = parallele_wege([(5, 5)] * 4, 1)
    assert N.kantenzusammenhang(vier) == 4


def test_k_gleich_lambda_trennt_die_beste_menge():
    zyklus, verz = netz_aus([(0, 1, 1, 1), (1, 2, 1, 1), (2, 3, 1, 1), (3, 0, 1, 1)], 0, 2)
    assert optimum(zyklus, verz, 1, True)[0] < INF
    assert optimum(zyklus, verz, 2, True)[0] == INF


def test_instanzen_sind_zusammenhaengend_und_deterministisch():
    for f in N.FAMILIEN:
        for seed in (0, 1, 999_999):
            a, b = N.instanz(f, seed), N.instanz(f, seed)
            assert (a.netz.kanten, a.netz.kosten, a.netz.s, a.netz.t, a.verz_mild, a.verz_stark) == (b.netz.kanten, b.netz.kosten, b.netz.s, b.netz.t, b.verz_mild, b.verz_stark)
            assert N.kantenzusammenhang(a.netz) >= 1 and a.netz.s != a.netz.t


def test_gitter_innen_hat_kantenzusammenhang_4():
    assert {N.kantenzusammenhang(N.instanz("gitter_innen", s).netz) for s in range(10)} == {4}


@pytest.mark.parametrize("param,wert", [("fam", "unsinn"), ("var", "x"), ("k", "99"), ("k", "-5"), ("seed", "abc"), ("seed", "99999999"), ("tie", "0"), ("tie", "77")])
def test_permalink_mit_ungueltigen_werten_wird_begrenzt_oder_ignoriert(param, wert):
    at = AppTest.from_file(APP, default_timeout=TIMEOUT)
    at.query_params[param] = wert
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    assert 1 <= at.sidebar.slider(key="nvt_k").value <= 4
    assert 1 <= at.sidebar.slider(key="nvt_tie").value <= 6
    assert at.sidebar.selectbox(key="nvt_familie").value in N.FAMILIEN_LIVE
    assert at.sidebar.selectbox(key="nvt_variante").value in ("mild", "stark", "entfernung")


def test_permalink_gueltige_werte_werden_uebernommen():
    at = AppTest.from_file(APP, default_timeout=TIMEOUT)
    at.query_params.update({"fam": "hub", "var": "stark", "k": "2", "seed": "17", "tie": "4"})
    at.run()
    assert not at.exception
    assert (at.sidebar.selectbox(key="nvt_familie").value, at.sidebar.selectbox(key="nvt_variante").value) == ("hub", "stark")
    assert (at.sidebar.slider(key="nvt_k").value, at.sidebar.number_input(key="nvt_seed").value, at.sidebar.slider(key="nvt_tie").value) == (2, 17, 4)
