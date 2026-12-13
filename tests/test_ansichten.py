"""Ansichten der App (AppTest): jedes Preset, jede Netzfamilie mit jeder Art der Störung, jede Auswahl der Experimente; keine Ausnahme, Kernfrage und Verdikte vorhanden."""

import os
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import nvt_constants as C

APP = str(Path(__file__).resolve().parent.parent / "app.py")
TIMEOUT = int(os.environ.get("APPTEST_TIMEOUT", "300"))
MELDUNGEN = ("info", "success", "warning")


def _app():
    at = AppTest.from_file(APP, default_timeout=TIMEOUT)
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    return at


def _texte(at):
    return [x.value for art in MELDUNGEN for x in getattr(at, art)]


def test_standardansicht_hat_ergebnis_kernfrage_und_alle_verdikte():
    at = _app()
    texte = _texte(at)
    assert any(t.startswith("Auf dieser Instanz (Gitter 5×5, Verzögerung mild, k = 3, Zufalls-Seed 47)") for t in texte)
    assert len(texte) >= 12                                         # Kernfrage und die Verdikte der sechs Experimente
    assert [m.label for m in at.metric] == ["Weglänge ohne Störung", "Weglänge nach der schlimmsten Störung", "Anteil Wegteilmenge", "Anteil gierig"]
    assert len(at.get("plotly_chart")) == 6                         # Netz, Treppe, k-Verlauf, zwei Wege, Falle, Gleichstand


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_jedes_preset_laeuft_ohne_ausnahme(name):
    at = _app()
    at.sidebar.button(key=f"preset_{name}").click().run()
    assert not at.exception, [str(e) for e in at.exception]
    assert _texte(at)


@pytest.mark.parametrize("variante", C.VARIANTEN)
@pytest.mark.parametrize("familie", C.FAMILIEN)
def test_jede_familie_mit_jeder_variante_bei_k_4(familie, variante):
    at = _app()
    at.sidebar.selectbox(key="nvt_familie").set_value(familie)
    at.sidebar.selectbox(key="nvt_variante").set_value(variante)
    at.sidebar.slider(key="nvt_k").set_value(4)
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    assert any(f"k = 4, Zufalls-Seed {C.DEFAULT_SEED})" in t for t in _texte(at))


@pytest.mark.parametrize("k", [1, 2, 3, 4])
def test_jedes_k(k):
    at = _app()
    at.sidebar.slider(key="nvt_k").set_value(k)
    at.run()
    assert not at.exception


def test_jede_auswahl_der_experimente_laeuft():
    at = _app()
    for key in ("nvt_e1_staerke", "nvt_e1_probe", "nvt_e2_staerke", "nvt_e6_staerke", "nvt_zeigen"):
        for option in list(at.radio(key=key).options):
            at.radio(key=key).set_value(option)
            at.run()
            assert not at.exception, (key, option, [str(e) for e in at.exception])


def test_regler_der_experimente_an_den_grenzen():
    at = _app()
    for key, lo, hi in (("nvt_e3_p", C.P_MIN, C.P_MAX), ("nvt_e4_vorlauf", C.VORLAUF_MIN, C.VORLAUF_MAX)):
        for wert in (lo, hi):
            at.slider(key=key).set_value(wert)
            at.run()
            assert not at.exception, (key, wert)


def test_netzauswahl_wird_bei_entfernung_ohne_groesste_verzoegerung_angeboten():
    at = _app()
    assert "größte Verzögerung" in at.radio(key="nvt_zeigen").options
    at.sidebar.selectbox(key="nvt_variante").set_value("entfernung")
    at.run()
    assert not at.exception and "größte Verzögerung" not in at.radio(key="nvt_zeigen").options
    at.sidebar.selectbox(key="nvt_variante").set_value("mild")
    at.run()
    assert not at.exception and "größte Verzögerung" in at.radio(key="nvt_zeigen").options
