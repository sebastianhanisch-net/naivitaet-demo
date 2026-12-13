"""Jede Zahl der README und der App kommt aus den eingefrorenen Messreihen (daten/*.json) oder aus einer Handrechnung und steht hier im Test.

Die Funktionen unten bauen die Tabellenzeilen und Sätze der README aus den Messreihen; die Tests prüfen, dass jede Zeile wörtlich in der README steht
(`tools/nvt_readme_zeilen.py` druckt dieselben Zeilen zum Einfügen). Ändert sich eine Messreihe, fällt die README auf; ändert jemand eine Zahl in der README von Hand, ebenfalls.
Zusätzlich stehen unten die Aussagen, die der Plan als Erwartung nannte, mit der Schranke, die ihre Entscheidungsregel im Kopf von tools/nvt_make_tables.py festlegt."""

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import nvt_auswertung as W  # noqa: E402
import nvt_evaluation as E  # noqa: E402
import nvt_netz as N  # noqa: E402
from nvt_regeln import REGEL_KURZ  # noqa: E402

README = (ROOT / "README.md").read_text(encoding="utf-8")
Z = E.zahl
G = E.ganz
KS = (2, 3, 4)
ALLE_REGELN = ("d", "c", "b1", "v", "b2", "g0", "g")


# ---------------------------------------------------------------------------------------------------------------------------- Zeilen der README

def zeilen_treppe(block="haupt"):
    """Anteil je Regel, k = 2 bis 4, mild und stark (drei Familien zusammen)."""
    r = {st: (E.raster(None, st) if block == "haupt" else _gitter8(st)) for st in ("mild", "stark")}
    kopf = "| Regel | mild k = 2 | mild k = 3 | mild k = 4 | stark k = 2 | stark k = 3 | stark k = 4 |"
    zeilen = [kopf, "|---|---|---|---|---|---|---|"]
    for regel in ALLE_REGELN:
        werte = [Z(W.anteil(r[st].zellen, k, regel)) for st in ("mild", "stark") for k in KS]
        zeilen.append(f"| {REGEL_KURZ[regel]} | " + " | ".join(werte) + " |")
    return zeilen


def _gitter8(staerke):
    d = W.lade("gitter8")["zellen"]
    return E.Raster((d[f"gitter8|{staerke}"],), "gitter8", 100, "Gitter 8×8, 100 Instanzen", False)


def zeilen_familien(k=4):
    kopf = "| Familie | Stärke | Betweenness | größte Verzögerung | Einzelwirkung | Wegteilmenge | gierig (Anfangsweg) | gierig |"
    zeilen = [kopf, "|---|---|---|---|---|---|---|---|"]
    for f in E.C.HAUPT_FAMILIEN:
        for st in ("mild", "stark"):
            r = E.raster(f, st)
            werte = [Z(W.anteil(r.zellen, k, x)) for x in ("c", "b1", "v", "b2", "g0", "g")]
            zeilen.append(f"| {N.FAMILIEN_KURZ[f]} | {st} | " + " | ".join(werte) + " |")
    return zeilen


def zeilen_treffer():
    """Treffer des Optimums von 900 Instanzen je Stärke und k."""
    r = {st: E.raster(None, st) for st in ("mild", "stark")}
    kopf = "| Regel | mild k = 1 | mild k = 2 | mild k = 3 | mild k = 4 | stark k = 1 | stark k = 2 | stark k = 3 | stark k = 4 |"
    zeilen = [kopf, "|---|---|---|---|---|---|---|---|---|"]
    for regel in ("c", "b1", "v", "b2", "g0", "g"):
        werte = [G(W.treffer(r[st].zellen, k, regel)[0]) for st in ("mild", "stark") for k in (1, 2, 3, 4)]
        zeilen.append(f"| {REGEL_KURZ[regel]} | " + " | ".join(werte) + " |")
    return zeilen


def zeilen_laeufe(k=4):
    """Dijkstra-Läufe zur Auswahl: Median (größter Wert) je Familie."""
    kopf = "| Familie | Optimum mild | Optimum stark | Wegteilmenge mild | gierig mild | Einzelwirkung mild |"
    zeilen = [kopf, "|---|---|---|---|---|---|"]
    for f in (*E.C.HAUPT_FAMILIEN, None):
        rm, rs = E.raster(f, "mild"), E.raster(f, "stark")
        name = "alle drei Familien" if f is None else N.FAMILIEN_KURZ[f]

        def fmt(lauf):
            return f"{G(lauf[0])} ({G(lauf[2])})"

        zeilen.append(f"| {name} | {fmt(W.laeufe(rm.zellen, k, 'opt'))} | {fmt(W.laeufe(rs.zellen, k, 'opt'))} | {fmt(W.laeufe(rm.zellen, k, 'b2'))} | "
                      f"{fmt(W.laeufe(rm.zellen, k, 'g'))} | {fmt(W.laeufe(rm.zellen, k, 'v'))} |")
    return zeilen


def zeilen_entfernung():
    """Entfernung gegen starke und milde Verzögerung auf denselben Instanzen, nur k kleiner als der Kantenzusammenhang λ."""
    ent = E.raster(None, "entfernung")
    zeilen = ["| k | Instanzen mit k < λ | Variante | gierig | Wegteilmenge | Einzelwirkung | Betweenness |", "|---|---|---|---|---|---|---|"]
    for k in (1, 2, 3):
        nur = E.endliche_instanzen(ent.zellen, k)
        n = sum(len(x) for x in nur)
        for var in ("entfernung", "stark", "mild"):
            r = E.raster(None, var, block="entfernung")
            werte = [Z(W.anteil(r.zellen, k, x, 0, nur)) for x in ("g", "b2", "v", "c")]
            zeilen.append(f"| {k} | {G(n)} | {'Entfernung' if var == 'entfernung' else 'Verzögerung ' + var} | " + " | ".join(werte) + " |")
    return zeilen


def zeilen_trennen():
    ent = E.raster(None, "entfernung")
    zeilen = ["| Kantenzusammenhang λ = k | Instanzen | gierig | Wegteilmenge | Einzelwirkung | Betweenness |", "|---|---|---|---|---|---|"]
    for lam in (1, 2, 3, 4):
        zaehler, n = E.trennen_zaehler(ent.zellen, lam, lam)
        zeilen.append(f"| {lam} | {G(n)} | " + " | ".join(G(zaehler[x]) for x in ("g", "b2", "v", "c")) + " |")
    return zeilen


def zeilen_lambda():
    """Verteilung des Kantenzusammenhangs λ in der Entfernungs-Reihe."""
    d = W.lade("entfernung")["zellen"]
    zeilen = ["| Familie | λ = 1 | λ = 2 | λ = 3 | λ = 4 | λ = 5 |", "|---|---|---|---|---|---|"]
    for f in E.C.ENTF_FAMILIEN:
        lam = d[f"{f}|entfernung"]["lam"]
        zeilen.append(f"| {N.FAMILIEN_KURZ[f]} | " + " | ".join(str(lam.count(x)) for x in (1, 2, 3, 4, 5)) + " |")
    return zeilen


def zeilen_gleichstand(k=4):
    zeilen = ["| Familie | Instanzen | mehr als ein kürzester Weg | Gleichstand der Betweenness an der Auswahlgrenze | gierig schwankt über sechs Seeds |", "|---|---|---|---|---|"]
    for z in E.gleichstand_tabelle(k):
        zeilen.append(f"| {z['familie']} | {z['n']} | {z['mehrere']} | {z['grenze_c']} | {z['g_schwankt']} |")
    return zeilen


def zeilen_skala(k=4):
    zeilen = ["| Stärke | cmax | Instanzen mit mehreren kürzesten Wegen | Betweenness | größte Verzögerung | Einzelwirkung | Wegteilmenge | gierig |", "|---|---|---|---|---|---|---|---|"]
    for st in ("mild", "stark"):
        for z in E.skala_zeilen(st, k):
            zeilen.append(f"| {st} | {z['cmax']} | {z['mehrere']} von {z['n']} | " + " | ".join(Z(z["anteile"][x]) for x in E.TREPPE) + " |")
    return zeilen


def zeilen_laufzeit_gitter8():
    r = {st: _gitter8(st) for st in ("mild", "stark")}
    zeilen = ["| k | Optimum mild, Läufe Median (größter Wert) | Optimum stark, Läufe Median (größter Wert) |", "|---|---|---|"]
    for k in KS:
        a, b = W.laeufe(r["mild"].zellen, k, "opt"), W.laeufe(r["stark"].zellen, k, "opt")
        zeilen.append(f"| {k} | {G(a[0])} ({G(a[2])}) | {G(b[0])} ({G(b[2])}) |")
    return zeilen


def saetze():
    """Einzelzahlen in Sätzen: (Name, wörtlicher Wortlaut in der README)."""
    r = {st: E.raster(None, st) for st in ("mild", "stark")}
    zellen = r["mild"].zellen + r["stark"].zellen
    mehr, gleich, weniger = W.g_gegen_b2(zellen)
    g_hit = sum(W.treffer(r[st].zellen, k, "g")[0] for st in ("mild", "stark") for k in KS)
    n_hit = sum(W.treffer(r[st].zellen, k, "g")[1] for st in ("mild", "stark") for k in KS)
    ueber, gesamt = W.ueber_optimum(zellen)
    ueber_w, gesamt_w = W.ueber_optimum(tuple(W.lade("wiederholung")["zellen"].values()))
    out = [
        ("g gegen b2", f"gierig länger als die Wegteilmenge in {G(mehr)}, gleich in {G(gleich)}, kürzer in {G(weniger)} von {G(mehr + gleich + weniger)} Fällen"),
        ("g Treffer", f"gierig trifft das Optimum in {G(g_hit)} von {G(n_hit)} Fällen"),
        ("über Optimum", f"{ueber} von {G(gesamt)} Werten liegen über dem Optimum"),
        ("über Optimum, Wiederholung", f"{ueber_w} von {G(gesamt_w)} Werten liegen über dem Optimum (Wiederholung)"),
    ]
    mw = []
    for f in E.C.HAUPT_FAMILIEN:
        mw.append(f"{N.FAMILIEN_KURZ[f]} {W.mehrere_wege(E.raster(f, 'mild').zellen)[0]}")
    out.append(("mehrere Wege", "Instanzen mit mehr als einem kürzesten Weg (mild, von je 300): " + ", ".join(mw)))
    hub = [E.hub_gegenfall(k, "mild")[0] for k in KS]
    out.append(("Hub-Weg höchstens k Kanten", f"in {G(hub[0])} Instanzen bei k = 2, in {G(hub[1])} bei k = 3 und in {G(hub[2])} bei k = 4 (von je 300)"))
    ge = W.lade("haupt")["zellen"]
    g0b2 = max(abs(W.anteil(r[st].zellen, k, "g0") - W.anteil(r[st].zellen, k, "b2")) for st in ("mild", "stark") for k in KS)
    gg0 = min(W.anteil(r[st].zellen, k, "g") - W.anteil(r[st].zellen, k, "g0") for st in ("mild", "stark") for k in KS)
    out.append(("g0 gegen b2", f"Abstand zwischen gierig (Anfangsweg) und Wegteilmenge höchstens {Z(g0b2, 3)}"))
    out.append(("g gegen g0", f"Abstand zwischen gierig und gierig (Anfangsweg) mindestens {Z(gg0, 3)}"))
    gut, zellen_n, spann = E.gleichstand_reihe()
    out.append(("Gleichstand Rangfolge", f"Rangfolge in {gut} von {zellen_n} Zellen unter allen sechs Gleichstands-Seeds, größte Spannweite des Anteils {Z(spann, 3)}"))
    streng, gesamt_s, spann_s = E.skala_pruefung()
    out.append(("Skala Rangfolge", f"Rangfolge in {streng} von {gesamt_s} Zeilen, größte Veränderung des Anteils über cmax {Z(spann_s, 3)}"))
    assert ge  # die Hauptreihe liegt vor
    return out


# ---------------------------------------------------------------------------------------------------------------------------- Tests: README gegen Messreihen

ZEILEN = {
    "treppe": zeilen_treppe, "familien": zeilen_familien, "treffer": zeilen_treffer, "laeufe": zeilen_laeufe, "entfernung": zeilen_entfernung,
    "trennen": zeilen_trennen, "lambda": zeilen_lambda, "gleichstand": zeilen_gleichstand, "skala": zeilen_skala, "laufzeit_gitter8": zeilen_laufzeit_gitter8,
    "treppe_gitter8": lambda: zeilen_treppe("gitter8"),
}


@pytest.mark.parametrize("name", list(ZEILEN))
def test_readme_tabelle_steht_wie_gemessen(name):
    zeilen = ZEILEN[name]()
    fehlt = [z for z in zeilen if z not in README]
    assert not fehlt, f"Tabelle {name}: Zeilen fehlen oder weichen ab:\n" + "\n".join(fehlt)


def test_readme_saetze_stehen_wie_gemessen():
    fehlt = [f"{n}: {s}" for n, s in saetze() if s not in README]
    assert not fehlt, "\n".join(fehlt)


# ---------------------------------------------------------------------------------------------------------------------------- Tests: die Entscheidungsregeln

def _roh():
    return {st: E.raster(None, st) for st in ("mild", "stark")}


def test_k1_einzelwirkung_wegteilmenge_gierig_treffen_das_optimum_in_jeder_instanz():
    for st, r in _roh().items():
        for regel in ("v", "b2", "g", "g0"):
            h, n = W.treffer(r.zellen, 1, regel)
            assert (h, n) == (900, 900), (st, regel)


def test_keine_regel_uebertrifft_das_optimum():
    for block in ("haupt", "wiederholung", "gitter8", "skala"):
        zellen = tuple(W.lade(block)["zellen"].values())
        assert W.ueber_optimum(zellen)[0] == 0, block
    ent = tuple(W.lade("entfernung")["zellen"].values())
    assert W.ueber_optimum(ent)[0] == 0


def test_rangfolge_der_treppe_in_allen_zellen_streng():
    for st, r in _roh().items():
        for k in KS:
            assert W.rangfolge_streng(r.zellen, k), (st, k)
    for st in ("mild", "stark"):
        rw = tuple(W.lade("wiederholung")["zellen"][f"{f}|{st}"] for f in E.C.HAUPT_FAMILIEN)
        for k in KS:
            assert W.rangfolge_streng(rw, k), ("Wiederholung", st, k)


def test_rangfolge_auf_gitter8_in_allen_sechs_zellen_streng():
    for st in ("mild", "stark"):
        for k in KS:
            assert W.rangfolge_streng(_gitter8(st).zellen, k), (st, k)


def test_k4_kontrollregel_liegt_auf_der_wegteilmenge():
    """K4 (Teil 1): gierig mit Kandidaten nur auf dem Anfangsweg liegt in jeder Zelle höchstens 0,01 neben der Wegteilmenge."""
    for r in _roh().values():
        for k in KS:
            assert abs(W.anteil(r.zellen, k, "g0") - W.anteil(r.zellen, k, "b2")) <= 0.01


def test_k4_abstand_gierig_zur_kontrolle_misst_die_neuberechnung_nicht_die_ursache():
    """K4 (Teil 2): Die Schranke 0,10 der Entscheidungsregel wird in einer Zelle knapp verfehlt (0,099); die README sagt darum nur, was gemessen ist."""
    r = _roh()["mild"]
    d = W.anteil(r.zellen, 2, "g") - W.anteil(r.zellen, 2, "g0")
    assert 0.09 < d < 0.10
    for rr in _roh().values():
        for k in KS:
            assert W.anteil(rr.zellen, k, "g") - W.anteil(rr.zellen, k, "g0") > 0.09


def test_k5_hub_wegteilmenge_gleich_groesste_verzoegerung_wenn_der_weg_hoechstens_k_kanten_hat():
    for st in ("mild", "stark"):
        for k in KS:
            klein, n, gleich = E.hub_gegenfall(k, st)
            assert klein > 0 and gleich == klein, (st, k)


def test_k6_gleichstand_ordnet_die_treppe_nicht_um():
    gut, zellen, spann = E.gleichstand_reihe()
    assert gut == zellen == 6
    assert spann <= 0.02


def test_k7_entfernung_liegt_nahe_an_starker_verzoegerung():
    ent = E.raster(None, "entfernung")
    sta = E.raster(None, "stark", block="entfernung")
    for k in (2, 3):
        nur = E.endliche_instanzen(ent.zellen, k)
        for x in ("g", "b2", "v", "c"):
            assert abs(W.anteil(ent.zellen, k, x, 0, nur) - W.anteil(sta.zellen, k, x, 0, nur)) <= 0.03, (k, x)


def test_theorem_lambda_2_k_2_einzelwirkung_und_wegteilmenge_trennen_nie():
    ent = E.raster(None, "entfernung")
    for t in range(4):
        geprueft = 0
        for z in ent.zellen:
            idx = W.mit_nur(z, lambda i, z=z: z["lam"][i] == 2)
            geprueft += len(idx)
            for regel in ("v", "b2"):
                assert W.trennt(z, 2, regel, t, idx)[0] == 0, (regel, t)
        assert geprueft == 93


def test_k10_rangfolge_haelt_bei_jeder_fahrzeitspannweite():
    streng, gesamt, spann = E.skala_pruefung()
    assert streng == gesamt == 18
    assert spann <= 0.1


def test_instanzen_mit_mehreren_kuerzesten_wegen_gibt_es_in_jeder_familie():
    for f in E.C.HAUPT_FAMILIEN:
        mw, n = W.mehrere_wege(E.raster(f, "mild").zellen)
        assert 0 < mw < n


def test_stichprobengroessen():
    d = W.lade("haupt")["zellen"]
    assert {len(z["seeds"]) for z in d.values()} == {300}
    assert {len(z["seeds"]) for z in W.lade("entfernung")["zellen"].values()} == {100}
    assert {len(z["seeds"]) for z in W.lade("skala")["zellen"].values()} == {100}
    assert {len(z["seeds"]) for z in W.lade("gitter8")["zellen"].values()} == {100}


def test_mild_und_stark_teilen_keine_zufalls_seeds_in_der_hauptreihe():
    d = W.lade("haupt")["zellen"]
    for f in E.C.HAUPT_FAMILIEN:
        assert not set(d[f"{f}|mild"]["seeds"]) & set(d[f"{f}|stark"]["seeds"])


def test_netzfamilien_haben_die_genannte_kantenzahl():
    for f, m in N.KANTENZAHL.items():
        assert N.instanz(f, 1).netz.m == m
    d = W.lade("haupt")["zellen"]
    for key, z in d.items():
        assert set(z["m"]) == {N.KANTENZAHL[key.split("|")[0]]}
