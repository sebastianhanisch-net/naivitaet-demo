"""Der Preis der Naivität – Faustregeln gegen die schlimmste Störung - interaktive Konzept-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Ein Fahrzeug nimmt den kürzesten Weg, eine Störung trifft höchstens k Kanten: Wie viel des schlimmsten Falls findet eine Faustregel, die die Reaktion des Fahrzeugs nicht
oder nur teilweise mitrechnet, gegen den exakten Angreifer? Aufbau und Regeln stehen im DEMO-PLAYBOOK.md (§2).

Lauffähig mit: streamlit run app.py
"""
# ruff: noqa: E402  (die Hilfsimporte stehen absichtlich hinter dem ersten Aufruf von modul_frisch)

from dataclasses import replace

import streamlit as st

import modul_frisch

modul_frisch.aktualisieren(__file__)      # vor den Hilfsimporten: nach einem Update neu laden, bevor Namen importiert werden

import nvt_algorithm as A
import nvt_constants as C
import nvt_evaluation as E
import nvt_experimente as X
import nvt_netz as N
import nvt_texts as TX
import nvt_visualization as V
from nvt_layout import dunkles_design, kopf_css
from nvt_presets import (
    bounds,
    init_session_state_defaults,
    load_permalink_settings,
    randomize_seed,
    sidebar_presets,
    sync_query_params,
)
from nvt_regeln import REGEL_KURZ
from nvt_weg import INF

modul_frisch.aktualisieren(__file__)      # zweiter Aufruf: Stand der eben erst geladenen Hilfsmodule merken

st.set_page_config(page_title="Der Preis der Naivität – Sebastian Hanisch", layout="wide")


@st.cache_data(show_spinner=False)
def _analysis(settings):
    return E.analyse(settings)


@st.cache_data(show_spinner=False)
def _positionen(familie, seed):
    return V.positionen(N.instanz(familie, seed).netz)


@st.cache_data(show_spinner=False)
def _gleichstand_live(settings):
    """Alle Regeln auf einer Instanz unter jedem der sechs Gleichstands-Seeds: {Regel: [Länge je Seed]} (unendlich als None) und das Optimum."""
    ins = N.instanz(settings.familie, settings.seed)
    entf = settings.variante == "entfernung"
    e = A.bewerte_instanz(ins.netz, ins.verzoegerung(settings.variante), entf, settings.seed, (settings.k,), tuple(range(6)))
    laengen = {r: [None if e["regeln"][t][settings.k][r].laenge == INF else e["regeln"][t][settings.k][r].laenge for t in range(6)]
               for r in E.regeln_in_reihenfolge(entf) if r != "d"}
    opt = e["opt"][settings.k][0]
    return laengen, (None if opt == INF else opt)


@st.cache_data(show_spinner=False)
def _zwei_wege(p):
    return X.zwei_wege_zeilen(p)


@st.cache_data(show_spinner=False)
def _falle():
    return [X.falle_zeile(v) for v in range(C.VORLAUF_MIN, C.VORLAUF_MAX + 1)]


@st.cache_data(show_spinner=False)
def _gleichstand_reihe():
    return E.gleichstand_reihe()


@st.cache_data(show_spinner=False)
def _skala_pruefung():
    return E.skala_pruefung()


def _tabelle(zeilen):
    st.dataframe(zeilen, hide_index=True, width="stretch")


def _kanten_text(netz, kanten):
    return ", ".join(f"{netz.kanten[e][0]}–{netz.kanten[e][1]}" for e in kanten) if kanten else "–"


def _laeufe_text(lauf):
    return f"{E.ganz(lauf[0])} ({E.ganz(lauf[1])} bis {E.ganz(lauf[2])})"


def _staerke_radio(label, key):
    return st.radio(label, ("mild", "stark"), format_func=lambda s: C.VARIANTEN_TEXT[s], horizontal=True, key=key)


# Fester Kopf: nur der Titel bleibt beim Scrollen oben (Stylesheet in nvt_layout.py).
st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title("🧭 Der Preis der Naivität – Faustregeln gegen die schlimmste Störung")
st.caption("Was kostet es, die Reaktion des Fahrzeugs nur teilweise zu rechnen?")
st.markdown(TX.EINLEITUNG)

with st.expander("So funktioniert Der Preis der Naivität", expanded=True):
    st.markdown(TX.SO_FUNKTIONIERT)
    st.markdown("**Netzfamilien** (alle erfunden; jede Kante hat eine ganzzahlige Fahrzeit):")
    _tabelle([{"Familie": N.FAMILIEN_KURZ[f], "Kanten": N.KANTENZAHL[f], "Beschreibung": N.FAMILIEN[f]} for f in ("gitter", "gitter_innen", "hub", "zufall", "gitter8")])
    st.caption("Gitter 8×8 (112 Kanten) gibt es nur als eingefrorene Messreihe (README), nicht als wählbare Netzfamilie.")

st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Szenario zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()  # Schnellstart oben, das aktive Preset ist hervorgehoben
    st.header("⚙️ Einstellungen")
    st.markdown("**Instanz**")
    familie = st.selectbox("Netzfamilie", C.FAMILIEN, format_func=lambda f: N.FAMILIEN[f], key="nvt_familie", help="Gitter, Hub-Netz, Zufallsnetz; „innen“ legt Start und Ziel ins Innere des Gitters.")
    variante = st.selectbox("Art der Störung", C.VARIANTEN, format_func=lambda v: C.VARIANTEN_TEXT[v], key="nvt_variante",
                            help="Verzögerung: die gestörte Kante braucht länger. Entfernung: die Kante fällt weg (unendlich, wenn Start und Ziel getrennt sind).")
    k = st.slider("Zahl der gestörten Kanten k", *bounds("nvt_k"), key="nvt_k", help="Höchstens so viele Kanten darf die Störung treffen.")
    seed = st.number_input("Zufalls-Seed der Instanz", *bounds("nvt_seed"), key="nvt_seed", step=1)
    st.button("🎲 Neue Instanz generieren", width="stretch", on_click=randomize_seed)
    tie = st.slider("Gleichstands-Seed", *bounds("nvt_tie"), key="nvt_tie", help="Entscheidet, welcher von mehreren gleich guten Wegen und Kanten gewählt wird (Experiment 6). Der Wert des Optimums hängt nicht daran.")

sync_query_params({"nvt_familie": familie, "nvt_variante": variante, "nvt_k": int(k), "nvt_seed": int(seed), "nvt_tie": int(tie)})

settings = E.Settings(familie, variante, int(k), int(seed), int(tie))
with st.spinner("Rechne alle Regeln und das Optimum …"):
    a = _analysis(settings)

# --- Ergebnis ------------------------------------------------------------------------------------------------------------------------------

st.markdown("## 🎯 Ergebnis")
zg, zb2 = E.zeile_von(a, "g"), E.zeile_von(a, "b2")
m1, m2, m3, m4 = st.columns(4)
m1.metric("Weglänge ohne Störung", E.zahl(a.L0, 0), delta=f"{a.wl} Kanten, {a.npaths} kürzeste Wege", delta_color="off")
m2.metric("Weglänge nach der schlimmsten Störung", E.zahl(a.opt, 0), delta=("getrennt" if a.opt == INF else f"+{E.zahl(a.opt - a.L0, 0)} (Optimum)"), delta_color="off")
m3.metric("Anteil Wegteilmenge", "–" if zb2.anteil is None else E.zahl(zb2.anteil), delta="Zuwachs der Regel ÷ Zuwachs des Optimums", delta_color="off")
m4.metric("Anteil gierig", "–" if zg.anteil is None else E.zahl(zg.anteil), delta="Zuwachs der Regel ÷ Zuwachs des Optimums", delta_color="off")

optionen = ["opt", "g", "b2", "v", "c"] + ([] if variante == "entfernung" else ["b1"])
if st.session_state.get("nvt_zeigen") not in optionen:
    st.session_state["nvt_zeigen"] = "opt"
zeigen = st.radio("Störung im Netz zeigen", optionen, horizontal=True, key="nvt_zeigen",
                  format_func=lambda r: "Optimum (eine von möglicherweise mehreren)" if r == "opt" else REGEL_KURZ[r])
weg0, gestoert, neuweg = E.bild_daten(a, zeigen)
st.plotly_chart(V.build_netz(a.ins.netz, a.ins.verzoegerung(variante), _positionen(familie, int(seed)), weg0, gestoert, neuweg, entfernung=variante == "entfernung"),
                width="stretch", key="netz_chart")
st.caption("Blau: kürzester Weg ohne Störung. Rot gestrichelt: gestörte Kanten (Fahrzeit und Verzögerung an der Kante). Grün gepunktet: kürzester Weg nach der Störung; "
           "fehlt er, sind Start und Ziel getrennt. Fahren Sie über die Kantenmitten für Nummer, Fahrzeit und Verzögerung.")

tab = []
for z in a.zeilen:
    if z.regel == "d":
        tab.append({"Regel": z.name, "Gewählte Kanten": f"{k} zufällige (Mittel über 20 Ziehungen)", "Weglänge danach": E.zahl(z.laenge, 1), "Anteil": "–" if z.anteil is None else E.zahl(z.anteil),
                    "Optimum erreicht": "–", "Läufe zur Auswahl": "–", "Gleichstand an der Auswahlgrenze": "–"})
        continue
    lauf = f"{E.ganz(z.quellen)} Quellen (Betweenness)" if z.regel == "c" else E.ganz(z.laeufe)
    tab.append({"Regel": z.name, "Gewählte Kanten": _kanten_text(a.ins.netz, z.kanten), "Weglänge danach": E.zahl(z.laenge, 0), "Anteil": "–" if z.anteil is None else E.zahl(z.anteil),
                "Optimum erreicht": "ja" if z.treffer else "nein", "Läufe zur Auswahl": lauf, "Gleichstand an der Auswahlgrenze": "ja" if z.tie else "nein"})
tab.append({"Regel": "Optimum (Verzweigung)", "Gewählte Kanten": _kanten_text(a.ins.netz, a.opt_menge) + " (eine von möglicherweise mehreren)", "Weglänge danach": E.zahl(a.opt, 0), "Anteil": "1,00" if a.opt != INF and a.opt > a.L0 else "–",
            "Optimum erreicht": "–", "Läufe zur Auswahl": E.ganz(a.opt_laeufe), "Gleichstand an der Auswahlgrenze": "–"})
_tabelle(tab)
st.caption("Läufe zur Auswahl: Dijkstra-Läufe, die die Regel für ihre Auswahl braucht, ohne die Bewertung der gewählten Menge; die Betweenness rechnet stattdessen von jedem Knoten aus (Quellen). "
           "Kanten stehen als Knotenpaare (Start–Ziel der Kante).")

# --- Kernfrage -----------------------------------------------------------------------------------------------------------------------------

st.markdown("## ❓ Kernfrage: Wie viel des schlimmsten Falls findet die Faustregel?")
kind, text = E.verdict_instanz(a)
getattr(st, kind)(text)

st.markdown("---")

# --- Experiment 1: die Treppe --------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 1: Die Treppe der Regeln")
st.caption("Eingefrorene Messreihe: je Familie und Stärke 300 Zufallsnetze mit festen Zufalls-Seeds (Erzeuger `tools/nvt_make_tables.py`), k wie in der Seitenleiste. "
           "Das berücksichtigte Wissen über die Reaktion des Fahrzeugs (gar nicht, einzeln, exakt, Schritt für Schritt neu) wächst von Stufe zu Stufe; die Kandidaten schrumpfen von allen Kanten auf die Kanten des Weges.")
c1, c2 = st.columns(2)
with c1:
    staerke1 = _staerke_radio("Stärke der Verzögerung", "nvt_e1_staerke")
with c2:
    probe1 = st.radio("Stichprobe", ("alle", *C.HAUPT_FAMILIEN), format_func=lambda f: "alle drei Familien zusammen" if f == "alle" else N.FAMILIEN_KURZ[f], horizontal=True, key="nvt_e1_probe")
r1 = E.raster(None if probe1 == "alle" else probe1, staerke1)
zeilen1, n1, mittel1, opt_l1 = E.treppe_zeilen(r1, int(k))
st.plotly_chart(V.build_treppe(zeilen1), width="stretch", key="treppe_chart")
_tabelle([{"Regel": z["name"], "Anteil": "–" if z["anteil"] != z["anteil"] else E.zahl(z["anteil"]),
           "Optimum erreicht": "–" if z["treffer"] is None else f"{E.ganz(z['treffer'])} von {E.ganz(z['n'])}",
           "Läufe zur Auswahl (Median, kleinster bis größter Wert)": "20 Ziehungen" if z["regel"] == "d" else ("Betweenness: n Quellen" if z["regel"] == "c" else _laeufe_text(z["laeufe"]))}
          for z in zeilen1] + [{"Regel": "Optimum (Verzweigung)", "Anteil": "1,00", "Optimum erreicht": "–", "Läufe zur Auswahl (Median, kleinster bis größter Wert)": _laeufe_text(opt_l1)}])
kind, text = E.verdict_treppe(r1, int(k), zeilen1, n1, mittel1)
getattr(st, kind)(text)
st.markdown("**Je Familie** (dieselbe Stärke und dasselbe k): Die gepoolte Zahl verdeckt, dass die Familien weit auseinanderliegen und der exakte Maßstab sehr verschieden viel kostet.")
_tabelle([{"Familie": z["familie"], "Instanzen": z["n"], **{REGEL_KURZ[x]: E.zahl(v) for x, v in z["anteile"].items() if x in E.TREPPE}, "gierig (Anfangsweg)": E.zahl(z["anteile"]["g0"]),
           "Optimum (Läufe, Median)": E.ganz(z["opt_median"]), "Optimum (Läufe, größter Wert)": E.ganz(z["opt_max"])} for z in E.familien_tabelle(staerke1, int(k))])
st.caption("Gitter 8×8 (112 Kanten, je Stärke 100 Instanzen) liegt nicht in dieser Tabelle; sein exakter Maßstab braucht bei k = 4 im Median mehrere tausend Dijkstra-Läufe (README).")

st.markdown("---")

# --- Experiment 2: k wächst ----------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 2: Wächst der Abstand mit k?")
st.caption("Dieselbe Messreihe, drei Familien zusammen, k = 1 bis 4. Mit k = 1 kosten Einzelwirkung, Wegteilmenge und gierig nichts; danach öffnet sich der Abstand zwischen den Regeln mit und ohne Neuberechnung.")
staerke2 = _staerke_radio("Stärke der Verzögerung", "nvt_e2_staerke")
r2 = E.raster(None, staerke2)
anteile2 = E.anteile_je_k(r2)
st.plotly_chart(V.build_k_linien(anteile2, E.TREPPE, REGEL_KURZ), width="stretch", key="k_chart")
z1, n_k1, _, _ = E.treppe_zeilen(r2, 1)
treffer1 = {z["regel"]: z["treffer"] for z in z1 if z["regel"] in ("v", "b2", "g")}
kind, text = E.verdict_k(anteile2, staerke2, treffer1, n_k1)
getattr(st, kind)(text)
nk, nh, gl = E.hub_gegenfall(int(k), staerke2)
kind, text = E.verdict_hub(int(k), staerke2, nk, nh, gl)
getattr(st, kind)(text)

st.markdown("---")

# --- Experiment 3: zwei Wege ---------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 3: Zwei gleich lange Wege – warum die Wegteilmenge hängen bleibt")
st.caption("Konstruiertes Netz, live gerechnet: p kantendisjunkte Wege von Start zu Ziel, je zwei Kanten mit Fahrzeit 5 und Verzögerung 10 (Weglänge 10). "
           "Verlängert wird erst, wenn auf jedem Weg eine Kante gestört ist.")
p3 = st.slider("Zahl p der gleich langen Wege", C.P_MIN, C.P_MAX, C.DEFAULT_P, key="nvt_e3_p")
zeilen3 = _zwei_wege(int(p3))
st.plotly_chart(V.build_zwei_wege(zeilen3), width="stretch", key="zwei_wege_chart")
_tabelle([{"k": z["k"], "Optimum (Verzweigung)": z["opt"], "Optimum (Aufzählung aller Kantenmengen)": z["aufz"], "Optimum (Formel)": z["formel"], "Wegteilmenge": z["b2"], "Einzelwirkung": z["v"], "gierig": z["g"]} for z in zeilen3])
kind, text = E.verdict_zweiwege(int(p3), zeilen3)
getattr(st, kind)(text)
st.caption("Die Formel für das Optimum steht unter 📐 Mathematische Formulierung. Dass dieser Mechanismus auch in den Zufallsnetzen wirkt, zeigt die Demo nicht (nur die Kontrolle in Experiment 1).")

st.markdown("---")

# --- Experiment 4: die Falle ---------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 4: Die Falle des Weglängen-Verhältnisses")
st.caption("Konstruiertes Netz, live gerechnet: ein Vorlauf vor dem Start (Fahrzeit, ohne Verzögerung) verlängert jeden Weg gleich. Der Zuwachs und damit der Anteil ändern sich nicht, das Verhältnis der Weglängen schon.")
vorlauf = st.slider("Vorlauf vor dem Start (Fahrzeit)", C.VORLAUF_MIN, C.VORLAUF_MAX, C.DEFAULT_VORLAUF, key="nvt_e4_vorlauf")
zeilen4 = _falle()
st.plotly_chart(V.build_falle([z["vorlauf"] for z in zeilen4], [z["anteil"] for z in zeilen4], [z["verhaeltnis"] for z in zeilen4]), width="stretch", key="falle_chart")
kind, text = E.verdict_falle(zeilen4[int(vorlauf)], zeilen4[0])
getattr(st, kind)(text)
st.markdown("**In der Messreihe** (Verzögerung mild, drei Familien, k wie in der Seitenleiste): Anteil des Zuwachses gegen das Verhältnis der Weglängen (Σ Länge der Regel ÷ Σ Länge des Optimums).")
vz = E.verhaeltnis_zeilen(int(k))
_tabelle([{"Regel": z["name"], "Anteil": E.zahl(z["anteil"]), "Weglängen-Verhältnis": E.zahl(z["verhaeltnis"])} for z in vz])
kind, text = E.verdict_verhaeltnis(int(k), "mild", vz)
getattr(st, kind)(text)

st.markdown("---")

# --- Experiment 5: Entfernung --------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 5: Entfernung statt Verzögerung")
st.caption("Fällt die Kante weg, kann die Störung das Netz trennen (Weglänge unendlich). Live: diese Instanz aus der Seitenleiste mit Entfernung. Eingefroren: 100 Instanzen je Familie (Gitter 5×5 innen, Zufallsnetz, Hub-Netz), "
           "dieselben Instanzen unter Entfernung und starker Verzögerung.")
a5 = _analysis(replace(settings, variante="entfernung"))
kind, text = E.verdict_instanz(a5)
getattr(st, kind)(text)
_tabelle([{"Regel": z.name, "Gewählte Kanten": _kanten_text(a5.ins.netz, z.kanten), "Weglänge danach": E.zahl(z.laenge, 0), "trennt Start und Ziel": "ja" if z.laenge == INF else "nein"} for z in a5.zeilen if z.regel != "d"]
        + [{"Regel": "Optimum (Verzweigung)", "Gewählte Kanten": _kanten_text(a5.ins.netz, a5.opt_menge), "Weglänge danach": E.zahl(a5.opt, 0), "trennt Start und Ziel": "ja" if a5.opt == INF else "nein"}])
ent, sta = E.raster(None, "entfernung"), E.raster(None, "stark", block="entfernung")
nur5 = E.endliche_instanzen(ent.zellen, int(k))
ze5, n5, _, _ = E.treppe_zeilen(ent, int(k))
zs5, _, _, _ = E.treppe_zeilen(sta, int(k), nur=nur5)
st.markdown("**Eingefroren, k kleiner als der Kantenzusammenhang λ** (k wie in der Seitenleiste; nur Instanzen, deren Optimum endlich ist):")
if n5:
    kind, text = E.verdict_entfernung(ze5, zs5, int(k), n5)
    if n5 < 30:
        text += f" Achtung: nur {n5} Instanzen, die Zahlen sind unsicher."
    getattr(st, kind)(text)
else:
    st.info(f"Für k = {int(k)} gibt es in dieser Stichprobe keine Instanz mit endlichem Optimum (k ist nie kleiner als λ).")
st.markdown("**Eingefroren, k = λ**: Zahl der Instanzen, in denen die Regel das Netz trennt:")
trenn_zeilen, lam_text = [], {}
for lam in (1, 2, 3, 4):
    zaehler, nl = E.trennen_zaehler(ent.zellen, lam, lam)
    trenn_zeilen.append({"λ = k": lam, "Instanzen": nl, **{REGEL_KURZ[r]: E.ganz(zaehler[r]) for r in ("g", "b2", "v", "c")}})
    lam_text[lam] = (zaehler, nl)
_tabelle(trenn_zeilen)
kind, text = E.verdict_trennen(2, *lam_text[2])
getattr(st, kind)(text)

st.markdown("---")

# --- Experiment 6: Gleichstand und Kostenspannweite ----------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 6: Gleichstände und Fahrzeitspannweite")
st.caption("Bei gleichen Schlüsseln entscheidet der Gleichstands-Seed, nie die Kantenreihenfolge. Live: diese Instanz unter allen sechs Gleichstands-Seeds.")
with st.spinner("Rechne die Instanz unter sechs Gleichstands-Seeds …"):
    laengen6, opt6 = _gleichstand_live(settings)
regeln6 = [r for r in ("c", "b1", "v", "b2", "g0", "g") if r in laengen6]
st.plotly_chart(V.build_gleichstand(laengen6, regeln6, REGEL_KURZ, opt6), width="stretch", key="gleichstand_chart")
gut6, zellen6, spann6 = _gleichstand_reihe()
kind, text = E.verdict_gleichstand(laengen6, gut6, zellen6, spann6)
getattr(st, kind)(text)
st.markdown("**Eingefroren je Familie** (Verzögerung mild, k wie in der Seitenleiste, 300 Instanzen je Familie):")
_tabelle([{"Familie": z["familie"], "Instanzen": z["n"], "mit mehr als einem kürzesten Weg": z["mehrere"], "Gleichstand der Betweenness an der Auswahlgrenze": z["grenze_c"], "gierig schwankt über die sechs Seeds": z["g_schwankt"]}
          for z in E.gleichstand_tabelle(int(k))])
st.markdown("**Fahrzeitspannweite** (Gitter 5×5 und Zufallsnetz zusammen, je 100 Instanzen, k wie in der Seitenleiste): Fahrzeiten 1 bis cmax, milde Verzögerung 1 bis cmax, starke Verzögerung cmax bis 4·cmax.")
sk_staerke = _staerke_radio("Stärke der Verzögerung", "nvt_e6_staerke")
_tabelle([{"cmax": z["cmax"], "Instanzen mit mehreren kürzesten Wegen": f"{z['mehrere']} von {z['n']}", **{REGEL_KURZ[x]: E.zahl(v) for x, v in z["anteile"].items()}} for z in E.skala_zeilen(sk_staerke, int(k))])
kind, text = E.verdict_skala(*_skala_pruefung())
getattr(st, kind)(text)

st.markdown("---")

# --- Grenzen -------------------------------------------------------------------------------------------------------------------------------

st.subheader("🚧 Wo die Annahmen enden")
st.markdown(TX.GRENZEN_TABELLE)

with st.expander("⚠️ Annahmen, Grenzen und bekannte Probleme"):
    st.markdown(TX.ANNAHMEN)

st.markdown("---")

with st.expander("📐 Mathematische Formulierung"):
    st.markdown(TX.MATHE_EINLEITUNG)
    st.markdown(TX.MATHE)

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html)."
)
