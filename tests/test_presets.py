"""Presets: Vollständigkeit, gültige Werte, Standard-Preset = Standardeinstellungen, und jede Aussage der Hilfetexte gegen die gerechnete Instanz."""

import pytest

import nvt_constants as C
import nvt_evaluation as ev
import nvt_netz as N
import nvt_presets as P
from nvt_weg import INF

NAMEN = list(C.PRESETS)


def _settings(name):
    return ev.Settings(**{"familie": C.PRESETS[name]["fam"], "variante": C.PRESETS[name]["var"], "k": C.PRESETS[name]["k"], "seed": C.PRESETS[name]["seed"], "tie": C.PRESETS[name]["tie"]})


def test_every_preset_has_help_and_all_keys():
    assert set(C.PRESETS) == set(C.PRESET_HELP)
    for name, preset in C.PRESETS.items():
        assert set(preset) == set(P.PRESET_KEYS), name
        assert C.PRESET_HELP[name]


def test_preset_values_are_valid():
    for preset in C.PRESETS.values():
        assert preset["fam"] in C.FAMILIEN and preset["var"] in C.VARIANTEN
        assert C.K_MIN <= preset["k"] <= C.K_MAX and 0 <= preset["seed"] <= C.SEED_MAX and C.TIE_MIN <= preset["tie"] <= C.TIE_MAX


def test_default_preset_equals_the_default_settings():
    assert _settings(NAMEN[0]) == ev.Settings()


def test_setting_specs_cover_every_preset_key():
    assert set(P.PRESET_KEYS.values()) == set(P.SETTING_SPECS)


def test_jede_familie_und_variante_gibt_es_in_den_reglern():
    assert set(C.FAMILIEN) == set(N.FAMILIEN_LIVE) and set(C.VARIANTEN) == set(C.VARIANTEN_TEXT) == set(C.VARIANTEN_KURZ)


# ----------------------------------------------------------------------------------------------------------------------------- Hilfetexte gegen die Rechnung

def test_standardfall_alle_regeln_liegen_auf_oder_unter_dem_optimum():
    a = ev.analyse(_settings(NAMEN[0]))
    assert a.opt > a.L0
    assert all(z.laenge <= a.opt for z in a.zeilen)


def test_eine_stoerung_wegkante_findet_das_optimum():
    a = ev.analyse(_settings(NAMEN[1]))
    assert a.settings.k == 1
    assert all(ev.zeile_von(a, r).laenge == a.opt for r in ("v", "b2", "g", "g0"))


def test_hub_preset_weg_hat_hoechstens_drei_kanten_und_drei_regeln_waehlen_dieselben_kanten():
    a = ev.analyse(_settings(NAMEN[2]))
    assert a.wl <= 3 == a.settings.k
    mengen = {frozenset(ev.zeile_von(a, r).kanten) for r in ("b1", "v", "b2")}
    assert len(mengen) == 1
    assert ev.zeile_von(a, "g").laenge > ev.zeile_von(a, "b2").laenge


def test_starkes_preset_wegteilmenge_bleibt_weit_zurueck_gierig_erreicht_das_optimum():
    a = ev.analyse(_settings(NAMEN[3]))
    assert ev.zeile_von(a, "b2").anteil <= 0.35 and ev.zeile_von(a, "g").anteil >= 0.9


def test_entfernungs_preset_gierig_trennt_wegteilmenge_nicht():
    a = ev.analyse(_settings(NAMEN[4]))
    assert a.opt == INF and a.lam <= a.settings.k
    assert ev.zeile_von(a, "g").laenge == INF and ev.zeile_von(a, "b2").laenge < INF


def test_gleichstands_preset_hat_zwei_kuerzeste_wege_und_gierig_haengt_am_seed():
    s = _settings(NAMEN[5])
    laengen, opts = set(), set()
    for t in range(1, 7):
        a = ev.analyse(ev.Settings(s.familie, s.variante, s.k, s.seed, t))
        laengen.add(ev.zeile_von(a, "g").laenge)
        opts.add(a.opt)
        assert a.npaths >= 2
    assert len(laengen) > 1 and len(opts) == 1        # der Wert des Optimums ist eindeutig, die Wahl von gierig nicht


@pytest.mark.parametrize("name", NAMEN)
def test_jedes_preset_hat_ein_verdikt_der_art_info_warning_oder_success(name):
    kind, text = ev.verdict_instanz(ev.analyse(_settings(name)))
    assert kind in ("info", "warning", "success") and text
