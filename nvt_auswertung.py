"""Auswertung der eingefrorenen Messreihen (daten/*.json) und einzelner Instanzen: Anteil, Treffer, Läufe, Gleichstand. Reine Funktionen.

Zähler und Nenner jeder Zahl:
  Anteil     = Summe über die Instanzen einer Zelle von (Länge nach der Regel minus Länge ohne Störung), geteilt durch dieselbe Summe für das Optimum
               (Verhältnis der Summen, nicht Mittel der Verhältnisse; Instanzen ohne Zuwachs des Optimums ändern die Summen nicht)
  Treffer    = Zahl der Instanzen, in denen die Länge nach der Regel gleich dem Optimum ist, durch die Zahl der Instanzen
  Läufe      = Dijkstra-Läufe zur Auswahl (Median, kleinster, größter Wert über die Instanzen einer Zelle); bei c nicht mitgezählt
Eine Zelle ist ein Eintrag zellen[„familie|variante“]; ihre Spalten haben je eine Instanz je Eintrag. Länge None heißt unendlich (getrennt)."""

import json
from functools import lru_cache
from pathlib import Path
from statistics import median

from nvt_weg import INF

DATEN = Path(__file__).resolve().parent / "daten"
KS = (1, 2, 3, 4)
STAERKEN = ("mild", "stark")


@lru_cache(maxsize=8)
def lade(block):
    """Eine eingefrorene Messreihe (daten/<block>.json); der Erzeuger ist tools/nvt_make_tables.py."""
    return json.loads((DATEN / f"{block}.json").read_text(encoding="utf-8"))


def _l(x):
    return INF if x is None else x


def spalte(zelle, k, regel, t=0):
    """Längen nach der Regel für die Instanzen der Zelle (None = unendlich). Für 'opt' das Optimum."""
    zk = zelle["k"][str(k)]
    if regel == "opt":
        return zk["opt"]
    return zk["L"][regel][t]


def _summen(zellen, k, regel, t=0, nur=None):
    """(Σ Zuwachs der Regel, Σ Zuwachs des Optimums, Zahl der Instanzen) über die Zellen; nur: Auswahl der Instanzen je Zelle (Liste von Indexlisten)."""
    zr = zo = n = 0
    for zi, zelle in enumerate(zellen):
        idx = range(len(zelle["L0"])) if nur is None else nur[zi]
        sp, op, l0 = spalte(zelle, k, regel, t), zelle["k"][str(k)]["opt"], zelle["L0"]
        for i in idx:
            zr += _l(sp[i]) - l0[i]
            zo += _l(op[i]) - l0[i]
            n += 1
    return zr, zo, n


def anteil(zellen, k, regel, t=0, nur=None):
    """Anteil (siehe Kopf); nan, wenn das Optimum nirgends über die Länge ohne Störung steigt."""
    if regel == "d":
        return anteil_zufall(zellen, k, nur)
    zr, zo, _ = _summen(zellen, k, regel, t, nur)
    return zr / zo if zo else float("nan")


def anteil_zufall(zellen, k, nur=None):
    """Anteil der Regel Zufall: Mittel über 20 Ziehungen je Instanz im Zähler (Instanzen mit getrennten Ziehungen zählen nicht, nur bei Entfernung)."""
    zr = zo = 0.0
    for zi, zelle in enumerate(zellen):
        idx = range(len(zelle["L0"])) if nur is None else nur[zi]
        zk = zelle["k"][str(k)]
        for i in idx:
            if zk["d_mittel"][i] is None:
                continue
            zr += zk["d_mittel"][i] - zelle["L0"][i]
            zo += _l(zk["opt"][i]) - zelle["L0"][i]
    return zr / zo if zo else float("nan")


def laengen_verhaeltnis(zellen, k, regel, t=0):
    """Σ Länge der Regel durch Σ Länge des Optimums (die „schönende“ Kennzahl, nur als Falle gezeigt)."""
    zr = sum(_l(x) for z in zellen for x in spalte(z, k, regel, t))
    zo = sum(_l(x) for z in zellen for x in z["k"][str(k)]["opt"])
    return zr / zo


def mittel_zuwachs_optimum(zellen, k):
    """Mittlerer Zuwachs des Optimums je Instanz (Nenner des Anteils geteilt durch die Instanzenzahl)."""
    _, zo, n = _summen(zellen, k, "b2")
    return zo / n


def treffer(zellen, k, regel, t=0, nur=None):
    """(Treffer, Instanzen): Zahl der Instanzen mit Länge gleich Optimum."""
    h = n = 0
    for zi, zelle in enumerate(zellen):
        idx = range(len(zelle["L0"])) if nur is None else nur[zi]
        sp, op = spalte(zelle, k, regel, t), zelle["k"][str(k)]["opt"]
        for i in idx:
            h += int(sp[i] == op[i])
            n += 1
    return h, n


def ueber_optimum(zellen, regeln=("b1", "v", "c", "b2", "g0", "g")):
    """(Zahl der Werte über dem Optimum, Zahl der Werte): muss 0 sein, eine Regel kann das Optimum nicht übertreffen."""
    über = gesamt = 0
    for z in zellen:
        for k in KS:
            op = z["k"][str(k)]["opt"]
            for r in regeln:
                if r not in z["k"][str(k)]["L"]:
                    continue
                for spalt in z["k"][str(k)]["L"][r]:
                    for a, b in zip(spalt, op):
                        gesamt += 1
                        über += int(_l(a) > _l(b))
    return über, gesamt


def laeufe(zellen, k, regel):
    """(Median, kleinster, größter Wert) der Dijkstra-Läufe zur Auswahl über alle Instanzen der Zellen; Regel 'opt': Läufe der Verzweigung."""
    xs = []
    for z in zellen:
        zk = z["k"][str(k)]
        xs += zk["bb"] if regel == "opt" else zk["lauf"][regel]
    return median(xs), min(xs), max(xs)


def g_gegen_b2(zellen, k_liste=(2, 3, 4), t=0):
    """(g länger, gleich, kürzer als b2): Zahl der (Instanz, k)-Fälle."""
    mehr = gleich = weniger = 0
    for z in zellen:
        for k in k_liste:
            for a, b in zip(spalte(z, k, "g", t), spalte(z, k, "b2", t)):
                mehr += int(a > b)
                gleich += int(a == b)
                weniger += int(a < b)
    return mehr, gleich, weniger


def rangfolge(zellen, k, t=0, regeln=("c", "b1", "v", "b2", "g")):
    """Die Regeln aufsteigend nach gepooltem Anteil (Gleichstand: Reihenfolge der Regeln wie angegeben)."""
    a = {r: anteil(zellen, k, r, t) for r in regeln}
    return tuple(sorted(regeln, key=lambda r: (a[r], regeln.index(r))))


def rangfolge_streng(zellen, k, t=0, regeln=("c", "b1", "v", "b2", "g")):
    """Stimmt die Reihenfolge der Regeln mit der Treppe überein, und sind alle Abstände echt positiv?"""
    a = [anteil(zellen, k, r, t) for r in regeln]
    return all(x < y for x, y in zip(a, a[1:]))


def spannweite_t(zellen, k, regel, ts):
    """(kleinster, größter) gepoolter Anteil über die Gleichstands-Seeds ts."""
    a = [anteil(zellen, k, regel, t) for t in ts]
    return min(a), max(a)


def schwankt(zellen, k, regel, ts):
    """Zahl der Instanzen, deren Weglänge nach der Regel über die Gleichstands-Seeds ts nicht gleich bleibt, und Zahl der Instanzen."""
    z_n = n = 0
    for z in zellen:
        cols = [spalte(z, k, regel, t) for t in ts]
        for vals in zip(*cols):
            z_n += int(len(set(vals)) > 1)
            n += 1
    return z_n, n


def auswahlgrenze(zellen, k, regel):
    """(Instanzen mit Gleichstand an der Auswahlgrenze, Instanzen) beim Gleichstands-Seed 0."""
    return sum(sum(z["k"][str(k)]["tie"][regel]) for z in zellen), sum(len(z["L0"]) for z in zellen)


def mehrere_wege(zellen):
    """(Instanzen mit mehr als einem kürzesten Weg, Instanzen)."""
    return sum(1 for z in zellen for x in z["np"] if x > 1), sum(len(z["np"]) for z in zellen)


def mit_nur(zelle, bedingung):
    """Indizes der Instanzen einer Zelle, für die bedingung(i) wahr ist (zum Einschränken, zum Beispiel k kleiner als λ)."""
    return [i for i in range(len(zelle["L0"])) if bedingung(i)]


def trennt(zelle, k, regel, t=0, nur=None):
    """(Zahl der Instanzen, in denen die Regel Start und Ziel trennt, Zahl der Instanzen); Regel 'd': erwartete Zahl (Anteil der 20 Ziehungen)."""
    idx = range(len(zelle["L0"])) if nur is None else nur
    if regel == "d":
        d = zelle["k"][str(k)]["d_getrennt"]
        return sum(d[i] for i in idx) / 20.0, len(idx)
    sp = spalte(zelle, k, regel, t)
    return sum(1 for i in idx if sp[i] is None), len(idx)


def bei_instanz(zelle, i, k, regel, t=0):
    """Länge einer Regel bei Instanz i, None = unendlich."""
    return spalte(zelle, k, regel, t)[i]
