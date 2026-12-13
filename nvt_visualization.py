"""Plotly-Abbildungen. Alle Achsen sind gesperrt (fixedrange), damit Touch-Geräte beim Scrollen nicht am Diagramm hängen bleiben.

Netze als Plotly-Graph: Gitter als Raster, Hub-Netz und Zufallsnetz nach einem festen Federmodell (Zufalls-Seed aus dem Netz); der unversehrte kürzeste Weg blau,
die gestörten Kanten rot gestrichelt, der kürzeste Weg nach der Störung grün."""

import math

import plotly.graph_objects as go

import nvt_constants as C
from nvt_rng import SplitMix64


def lock_axes(fig):
    fig.update_xaxes(fixedrange=True)
    fig.update_yaxes(fixedrange=True)
    return fig


def _base(fig, height=360, legend=True):
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=10, b=10), legend=dict(orientation="h", y=-0.22) if legend else None,
                      showlegend=legend, plot_bgcolor="rgba(0,0,0,0)")
    return lock_axes(fig)


# ----------------------------------------------------------------------------------------------------------------------------- Netz

def positionen(netz):
    """Knotenpositionen: Gitter als Raster, sonst ein festes Federmodell (Fruchterman-Reingold, 250 Schritte, Anfangslage aus einer Zufalls-Seed der Kantenliste)."""
    if netz.name.startswith("gitter"):
        spalten = int(netz.name.split("x")[1])
        return [(i % spalten, -(i // spalten)) for i in range(netz.n)]
    seed = sum((u * 31 + v) * (i + 1) for i, (u, v) in enumerate(netz.kanten)) % 1_000_003
    rng = SplitMix64(seed)
    n = netz.n
    x = [rng.random() * 2 - 1 for _ in range(n)]
    y = [rng.random() * 2 - 1 for _ in range(n)]
    k = math.sqrt(4.0 / n)
    temperatur = 0.2
    for _ in range(250):
        dx = [0.0] * n
        dy = [0.0] * n
        for i in range(n):
            for j in range(i + 1, n):
                ex, ey = x[i] - x[j], y[i] - y[j]
                d2 = ex * ex + ey * ey + 1e-9
                f = k * k / d2
                dx[i] += ex * f
                dy[i] += ey * f
                dx[j] -= ex * f
                dy[j] -= ey * f
        for u, v in netz.kanten:
            ex, ey = x[u] - x[v], y[u] - y[v]
            d = math.sqrt(ex * ex + ey * ey) + 1e-9
            f = d / k
            dx[u] -= ex / d * d * f
            dy[u] -= ey / d * d * f
            dx[v] += ex / d * d * f
            dy[v] += ey / d * d * f
        for i in range(n):
            d = math.sqrt(dx[i] * dx[i] + dy[i] * dy[i]) + 1e-9
            s = min(d, temperatur) / d
            x[i] += dx[i] * s
            y[i] += dy[i] * s
        temperatur *= 0.985
    return list(zip(x, y))


def _linien(netz, pos, kanten):
    xs, ys = [], []
    for e in kanten:
        u, v = netz.kanten[e]
        xs += [pos[u][0], pos[v][0], None]
        ys += [pos[u][1], pos[v][1], None]
    return xs, ys


def build_netz(netz, verz, pos, weg0, gestoert, neuweg, entfernung=False, hoehe=430):
    """Das Netz mit dem unversehrten Weg (blau), den gestörten Kanten (rot gestrichelt) und dem Weg nach der Störung (grün).

    Hover an den Kantenmitten: Nummer, Fahrzeit, Verzögerung. Ein getrenntes Netz (neuweg None) zeigt keinen grünen Weg."""
    fig = go.Figure()
    alle = [e for e in range(netz.m) if e not in set(weg0) and e not in set(gestoert) and e not in set(neuweg or ())]
    xs, ys = _linien(netz, pos, alle)
    fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines", line=dict(color=C.COLOR_KANTE, width=1.5), hoverinfo="skip", name="übrige Kanten"))
    xs, ys = _linien(netz, pos, [e for e in weg0 if e not in set(gestoert)])
    fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines", line=dict(color=C.COLOR_WEG, width=4), hoverinfo="skip", name="kürzester Weg ohne Störung"))
    if neuweg:
        xs, ys = _linien(netz, pos, [e for e in neuweg if e not in set(gestoert)])
        fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines", line=dict(color=C.COLOR_NEUWEG, width=4, dash="dot"), hoverinfo="skip", name="kürzester Weg nach der Störung"))
    if gestoert:
        xs, ys = _linien(netz, pos, gestoert)
        fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines", line=dict(color=C.COLOR_STOERUNG, width=5, dash="dash"), hoverinfo="skip",
                                 name="gestörte Kanten (entfernt)" if entfernung else "gestörte Kanten"))
    mx = [(pos[u][0] + pos[v][0]) / 2 for u, v in netz.kanten]
    my = [(pos[u][1] + pos[v][1]) / 2 for u, v in netz.kanten]
    text = [f"Kante {e}: Fahrzeit {netz.kosten[e]}" + ("" if entfernung else f", Verzögerung {verz[e]}") for e in range(netz.m)]
    fig.add_trace(go.Scatter(x=mx, y=my, mode="markers", marker=dict(size=9, color="rgba(0,0,0,0)"), hovertext=text, hoverinfo="text", showlegend=False))
    fig.add_trace(go.Scatter(x=[p[0] for p in pos], y=[p[1] for p in pos], mode="markers", marker=dict(size=9, color=C.COLOR_KNOTEN), hoverinfo="skip", showlegend=False))
    for knoten, beschriftung in ((netz.s, "Start"), (netz.t, "Ziel")):
        fig.add_annotation(x=pos[knoten][0], y=pos[knoten][1], text=f"<b>{beschriftung}</b>", showarrow=True, arrowhead=0, ax=0, ay=-22,
                           bgcolor="rgba(255,255,255,0.88)", font=dict(color="#222222"))
    for e in sorted(set(gestoert)):
        fig.add_annotation(x=mx[e], y=my[e], text=f"{netz.kosten[e]}" + ("" if entfernung else f"+{verz[e]}"), showarrow=False,
                           bgcolor="rgba(255,255,255,0.88)", font=dict(color=C.COLOR_STOERUNG, size=11))
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False, scaleanchor="x")
    return _base(fig, hoehe)


# ----------------------------------------------------------------------------------------------------------------------------- Balken und Linien

def build_treppe(zeilen, titel_achse="Anteil des Zuwachses des Optimums"):
    """Waagerechte Balken: Anteil je Regel (Reihenfolge der Treppe von unten nach oben)."""
    namen = [z["name"] for z in zeilen]
    werte = [z["anteil"] for z in zeilen]
    farben = [C.REGEL_FARBEN[z["regel"]] for z in zeilen]
    fig = go.Figure(go.Bar(y=namen, x=werte, orientation="h", marker_color=farben, text=[f"{w:.2f}".replace(".", ",") for w in werte], textposition="outside",
                           hovertemplate="%{y}: %{x:.3f}<extra></extra>"))
    fig.update_xaxes(title_text=titel_achse, range=[0, 1.12])
    fig.update_yaxes(autorange="reversed")
    return _base(fig, 330, legend=False)


def build_k_linien(anteile_je_k, regeln, namen):
    """Anteil je Regel über k = 1..4 (Linien)."""
    ks = sorted(anteile_je_k)
    fig = go.Figure()
    for r in regeln:
        fig.add_trace(go.Scatter(x=ks, y=[anteile_je_k[k][r] for k in ks], mode="lines+markers", name=namen[r], line=dict(color=C.REGEL_FARBEN[r], width=3),
                                 hovertemplate=namen[r] + ", k = %{x}: %{y:.3f}<extra></extra>"))
    fig.update_xaxes(title_text="Zahl der gestörten Kanten k", tickvals=ks)
    fig.update_yaxes(title_text="Anteil des Zuwachses des Optimums", range=[0, 1.05])
    return _base(fig, 360)


def build_zwei_wege(zeilen):
    """Optimum, Wegteilmenge und gierig über k (Weglänge)."""
    ks = [z["k"] for z in zeilen]
    fig = go.Figure()
    for schl, name, farbe in (("opt", "Optimum", C.REGEL_FARBEN["opt"]), ("g", "gierig", C.REGEL_FARBEN["g"]), ("b2", "Wegteilmenge", C.REGEL_FARBEN["b2"]), ("v", "Einzelwirkung", C.REGEL_FARBEN["v"])):
        fig.add_trace(go.Scatter(x=ks, y=[z[schl] for z in zeilen], mode="lines+markers", name=name, line=dict(color=farbe, width=3 if schl != "v" else 2, dash="dot" if schl == "v" else "solid"),
                                 hovertemplate=name + ", k = %{x}: %{y}<extra></extra>"))
    fig.update_xaxes(title_text="Zahl der gestörten Kanten k", tickvals=ks)
    fig.update_yaxes(title_text="Weglänge nach der Störung")
    return _base(fig, 330)


def build_falle(vorlaeufe, anteile, verhaeltnisse):
    """Anteil und Weglängen-Verhältnis über den Vorlauf: der Anteil bleibt, das Verhältnis wandert."""
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=vorlaeufe, y=anteile, mode="lines", name="Anteil des Zuwachses", line=dict(color=C.COLOR_WEG, width=3), hovertemplate="Vorlauf %{x}: %{y:.3f}<extra></extra>"))
    fig.add_trace(go.Scatter(x=vorlaeufe, y=verhaeltnisse, mode="lines", name="Weglängen-Verhältnis", line=dict(color=C.COLOR_STOERUNG, width=3, dash="dash"),
                             hovertemplate="Vorlauf %{x}: %{y:.3f}<extra></extra>"))
    fig.update_xaxes(title_text="Vorlauf vor dem Start (Fahrzeit)")
    fig.update_yaxes(title_text="Maß der Regel größte Verzögerung", range=[0, 1.05])
    return _base(fig, 320)


def build_gleichstand(laengen_je_t, regeln, namen, opt):
    """Weglänge je Regel über die sechs Gleichstands-Seeds (Punkte), das Optimum als Linie."""
    ts = list(range(1, 7))
    fig = go.Figure()
    for r in regeln:
        ys = [None if x is None else x for x in laengen_je_t[r]]
        fig.add_trace(go.Scatter(x=ts, y=ys, mode="lines+markers", name=namen[r], line=dict(color=C.REGEL_FARBEN[r], width=2), hovertemplate=namen[r] + ", Seed %{x}: %{y}<extra></extra>"))
    if opt is not None:
        fig.add_hline(y=opt, line=dict(color=C.REGEL_FARBEN["opt"], width=2, dash="dot"), annotation_text="Optimum", annotation_position="top left")
    fig.update_xaxes(title_text="Gleichstands-Seed", tickvals=ts)
    fig.update_yaxes(title_text="Weglänge nach der Störung")
    return _base(fig, 340)
