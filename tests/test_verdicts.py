"""Verdikte: reine Funktionen (Art, Text); jeder Text nennt Zähler, Nenner und Bedingung, und die Zahlen im Text stimmen mit der Rechnung überein."""

import pytest

import nvt_auswertung as W
import nvt_constants as C
import nvt_evaluation as E
import nvt_experimente as X
from nvt_weg import INF

ART = ("info", "warning", "success")


def _a(**kw):
    return E.analyse(E.Settings(**kw))


def test_zahlformat_dezimalkomma_und_tausenderpunkt():
    assert E.zahl(0.5) == "0,50" and E.zahl(INF) == "∞" and E.ganz(12345) == "12.345" and E.ganz(848.5) == "848,5" and E.ganz(7) == "7"


def test_verdict_instanz_nennt_zaehler_und_nenner_der_anteile():
    a = _a(familie="gitter", variante="mild", k=3, seed=47)
    kind, text = E.verdict_instanz(a)
    assert kind in ART
    dopt = a.opt - a.L0
    g = E.zeile_von(a, "g")
    assert f"gierig {E.zahl(g.zuwachs, 0)} ÷ {E.zahl(dopt, 0)} = {E.zahl(g.anteil)}" in text
    assert f"von {E.zahl(a.L0, 0)} auf {E.zahl(a.opt, 0)}" in text and "Zufalls-Seed 47" in text


def test_verdict_instanz_getrennt_nennt_die_trennenden_regeln():
    a = _a(familie="gitter_innen", variante="entfernung", k=4, seed=3)
    kind, text = E.verdict_instanz(a)
    assert kind == "warning" and "trennen: gierig" in text and f"λ = {a.lam}" in text


def test_verdict_instanz_ohne_zuwachs_sagt_dass_es_keinen_anteil_gibt():
    a = _a(familie="gitter", variante="mild", k=1, seed=47)
    assert E.verdict_instanz(a)[0] in ART
    # eine Instanz mit Optimum gleich L0: konstruiert über das Zwei-Wege-Netz mit k = 1 (Zuwachs 0)
    z = X.zwei_wege_zeilen(2)[0]
    assert z["opt"] == z["L0"]
    kind, text = E.verdict_zweiwege(2, X.zwei_wege_zeilen(2))
    assert "keinen Anteil" in text and "k = 1" in text


def test_verdict_treppe_reihenfolge_stammt_aus_den_zahlen():
    r = E.raster(None, "mild")
    zeilen, n, mittel, _ = E.treppe_zeilen(r, 3)
    kind, text = E.verdict_treppe(r, 3, zeilen, n, mittel)
    anteile = {z["regel"]: z["anteil"] for z in zeilen}
    erwartet = " < ".join(f"{name} {E.zahl(anteile[regel])}" for regel, name in (("c", "Betweenness"), ("b1", "größte Verzögerung"), ("v", "Einzelwirkung"), ("b2", "Wegteilmenge"), ("g", "gierig")))
    assert erwartet in text and "Nenner: 900 Instanzen" in text and kind in ART


def test_verdict_treppe_k1_sagt_in_allen_instanzen_nur_wenn_die_zaehlung_es_hergibt():
    r = E.raster(None, "mild")
    zeilen, n, mittel, _ = E.treppe_zeilen(r, 1)
    kind, text = E.verdict_treppe(r, 1, zeilen, n, mittel)
    assert kind == "success" and "in allen 900 Instanzen" in text
    assert "mit k = 1 kosten diese drei Regeln nichts" in text and "Faustregel nichts" not in text   # gilt nur für Einzelwirkung, Wegteilmenge, gierig (Betweenness und größte Verzögerung treffen bei k = 1 selten)
    assert W.treffer(r.zellen, 1, "c")[0] < 900 and W.treffer(r.zellen, 1, "b1")[0] < 900
    verfaelscht = [dict(z, treffer=(z["treffer"] - 1 if z["regel"] == "g" else z["treffer"])) for z in zeilen]
    kind, text = E.verdict_treppe(r, 1, verfaelscht, n, mittel)
    assert kind == "info" and "899 von 900" in text and "in allen" not in text


def test_verdict_treppe_ohne_endliche_instanzen_verweist_auf_experiment_5():
    r = E.raster(None, "entfernung")
    zeilen, n, mittel, _ = E.treppe_zeilen(r, 4, nur=[[] for _ in r.zellen])
    assert n == 0
    assert "Experiment 5" in E.verdict_treppe(r, 4, zeilen, n, mittel)[1]


def test_verdict_k_nennt_treffer_bei_k_1_mit_zaehler_und_nenner():
    r = E.raster(None, "stark")
    anteile = E.anteile_je_k(r)
    z1, n1, _, _ = E.treppe_zeilen(r, 1)
    treffer1 = {z["regel"]: z["treffer"] for z in z1 if z["regel"] in ("v", "b2", "g")}
    kind, text = E.verdict_k(anteile, "stark", treffer1, n1)
    assert "Einzelwirkung 900 von 900" in text and f"gierig bei {E.zahl(anteile[4]['g'])}" in text and kind in ART


def test_verdict_hub_zaehlt_aus_den_daten():
    klein, n, gleich = E.hub_gegenfall(3, "mild")
    kind, text = E.verdict_hub(3, "mild", klein, n, gleich)
    assert f"In {klein} von {n}" in text and f"in {gleich} von {klein}" in text


def test_verdict_zweiwege_nennt_den_anteil_je_k():
    zeilen = X.zwei_wege_zeilen(2)
    kind, text = E.verdict_zweiwege(2, zeilen)
    assert "k = 2: 0 ÷ 10" in text and "k = 4: 0 ÷ 20" in text and kind in ART


def test_verdict_falle_mit_und_ohne_vorlauf():
    z0, z50 = X.falle_zeile(0), X.falle_zeile(50)
    assert "nach rechts" in E.verdict_falle(z0, z0)[1]
    kind, text = E.verdict_falle(z50, z0)
    assert kind == "warning" and "(54 − 53) ÷ (59 − 53) = 0,167" in text and "54 ÷ 59 = 0,915" in text


def test_verdict_entfernung_und_trennen():
    ent, sta = E.raster(None, "entfernung"), E.raster(None, "stark", block="entfernung")
    nur = E.endliche_instanzen(ent.zellen, 2)
    ze, n, _, _ = E.treppe_zeilen(ent, 2)
    zs, _, _, _ = E.treppe_zeilen(sta, 2, nur=nur)
    assert n == 154
    kind, text = E.verdict_entfernung(ze, zs, 2, n)
    assert "154 Instanzen" in text and "gierig 0,89 gegen 0,89" in text
    zaehler, nl = E.trennen_zaehler(ent.zellen, 2, 2)
    kind, text = E.verdict_trennen(2, zaehler, nl)
    assert "93" in text and "gierig 46 von 93" in text and "Wegteilmenge 0 von 93" in text and "genau einmal" in text
    assert "keine Instanz" in E.verdict_trennen(7, {}, 0)[1]


def test_verdict_gleichstand_nennt_schwankende_regeln():
    laengen = {"g": [42, 42, 43, 41, 40, 42], "b2": [42] * 6}
    kind, text = E.verdict_gleichstand(laengen, 6, 6, 0.015)
    assert "schwankt die Weglänge über die sechs Gleichstands-Seeds bei: gierig." in text and "6 von 6 Zellen" in text and "0,015" in text
    assert "bleibt die Weglänge jeder Regel" in E.verdict_gleichstand({"g": [5] * 6}, 6, 6, 0.0)[1]


def test_verdict_skala_und_verhaeltnis():
    kind, text = E.verdict_skala(*E.skala_pruefung())
    assert "18 von 18" in text and kind in ART
    vz = E.verhaeltnis_zeilen(3)
    kind, text = E.verdict_verhaeltnis(3, "mild", vz)
    assert "Weglängen-Verhältnis" in text and all(z["verhaeltnis"] >= z["anteil"] for z in vz)


def test_reihenfolge_text_fasst_gleiche_anteile_mit_gleichheitszeichen_zusammen():
    assert E.reihenfolge_text({"b1": 0.4701, "v": 0.4704, "g": 0.9}) == "größte Verzögerung = Einzelwirkung 0,47 < gierig 0,90"


@pytest.mark.parametrize("variante", C.VARIANTEN)
def test_jede_variante_hat_ein_verdikt(variante):
    kind, text = E.verdict_instanz(_a(familie="zufall", variante=variante, k=2, seed=5))
    assert kind in ART and "Zufalls-Seed 5" in text


def test_raster_bestimmt_den_block_je_variante():
    assert E.raster("gitter", "mild").block == "haupt" and E.raster("gitter_innen", "mild").block == "entfernung"
    assert E.raster(None, "entfernung").block == "entfernung" and E.raster(None, "stark", block="entfernung").n == 100
    assert W.lade("haupt")["meta"]["n"] == 300


def test_grenzen_text_trennt_den_satz_bei_lambda_2_von_der_messung_bei_lambda_3_und_4():
    """Nach der unabhängigen Prüfung: bei λ = 2 ist „nie“ ein Satz (Schnittargument), bei λ = 3 und 4 nur die Messreihe (null Trennungen); die Betweenness kennt Start und Ziel nicht."""
    import nvt_texts as TX

    t = TX.GRENZEN_TABELLE
    assert "bei λ = 2 nie trennen (Schnittargument)" in t and "bei λ = 3 und 4 trennen sie in der Messreihe ebenfalls nie, das ist dort aber kein Satz" in t and "ab 2 nie" not in t
    ent = E.raster(None, "entfernung")
    for lam in (2, 3, 4):
        zaehler, n = E.trennen_zaehler(ent.zellen, lam, lam)
        assert n > 0 and zaehler["v"] == 0 and zaehler["b2"] == 0, lam
    assert "über alle Knotenpaare; die Regel kennt Start und Ziel nicht" in TX.SO_FUNKTIONIERT and "ohne Start und Ziel" not in TX.SO_FUNKTIONIERT
