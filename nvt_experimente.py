"""Die kleinen Netze der live gerechneten Experimente 3 (zwei Wege) und 4 (die Falle des Weglängen-Verhältnisses). Von Hand nachrechenbar.

Experiment 3: p kantendisjunkte Wege s–a–t, je zwei Kanten der Fahrzeit 5, jede Kante mit Verzögerung 10 (Weglänge 10 je Weg).
  Optimum bei k Störungen: 10 + 10 mal Abrundung(k / p) für k bis 2p. Die beste Teilmenge der Wegkanten stört nur Kanten eines Weges: sie bleibt bei 10.
Experiment 4: Vier Kanten auf dem Weg s–a–b–t (Fahrzeit 1, Verzögerung 4, 10, 6) mit Umwegen (a–x–b kostet 2 statt 1, b–y–z–t kostet 9 statt 1);
  ein Vorlauf vor dem Start (Fahrzeit v, Verzögerung 0) ändert den Zuwachs nicht, aber die Weglänge."""

from nvt_angriff import aufzaehlung, optimum
from nvt_netz import Netz
from nvt_regeln import kontext, regel_b1, regel_b2, regel_g, regel_v

ZWEI_WEGE_KOSTEN = 5
ZWEI_WEGE_VERZ = 10


def zwei_wege_netz(p):
    """p kantendisjunkte Wege mit je zwei Kanten (Knoten 0 = Start, 1 = Ziel, 2.. = Mitten); Rückgabe (Netz, Verzögerung je Kante)."""
    kanten, kosten, verz = [], [], []
    for i in range(p):
        mitte = 2 + i
        kanten += [(0, mitte), (mitte, 1)]
        kosten += [ZWEI_WEGE_KOSTEN, ZWEI_WEGE_KOSTEN]
        verz += [ZWEI_WEGE_VERZ, ZWEI_WEGE_VERZ]
    return Netz(2 + p, kanten, kosten, 0, 1, f"zwei_wege_{p}"), tuple(verz)


def optimum_formel(p, k):
    """Optimum bei p gleich langen Wegen mit je zwei Kanten und k <= 2p Störungen: 10 + 10 mal Abrundung(k / p)."""
    return 2 * ZWEI_WEGE_KOSTEN + ZWEI_WEGE_VERZ * (k // p)


def zwei_wege_zeilen(p, seed=1):
    """Je k = 1..2p: Optimum (Verzweigung), Optimum (Aufzählung), Formel, und die Länge nach den Regeln b2, v, g (Gleichstands-Seed 0)."""
    netz, verz = zwei_wege_netz(p)
    ctx = kontext(netz, verz, False, seed, 0)
    zeilen = []
    for k in range(1, 2 * p + 1):
        zeilen.append({
            "k": k, "L0": ctx.L0,
            "opt": optimum(netz, verz, k)[0], "aufz": aufzaehlung(netz, verz, k)[0], "formel": optimum_formel(p, k),
            "b2": regel_b2(ctx, k).laenge, "v": regel_v(ctx, k).laenge, "g": regel_g(ctx, k, None).laenge,
        })
    return zeilen


FALLE_KANTEN = ((0, 1), (1, 2), (2, 3), (1, 4), (4, 2), (2, 5), (5, 6), (6, 3))
FALLE_KOSTEN = (1, 1, 1, 1, 1, 3, 3, 3)
FALLE_VERZ = (4, 10, 6, 1, 1, 1, 1, 1)


def falle_netz(vorlauf):
    """Das Netz der Falle; vorlauf > 0 hängt einen Vorlauf der Fahrzeit `vorlauf` (Verzögerung 0) vor den Start."""
    kanten, kosten, verz = list(FALLE_KANTEN), list(FALLE_KOSTEN), list(FALLE_VERZ)
    if vorlauf > 0:
        kanten.append((7, 0))
        kosten.append(vorlauf)
        verz.append(0)
        return Netz(8, kanten, kosten, 7, 3, "falle"), tuple(verz)
    return Netz(7, kanten, kosten, 0, 3, "falle"), tuple(verz)


def falle_zeile(vorlauf, seed=1):
    """k = 1: Länge ohne Störung, nach der Regel größte Verzögerung (b1) und im Optimum; Anteil und Weglängen-Verhältnis."""
    netz, verz = falle_netz(vorlauf)
    ctx = kontext(netz, verz, False, seed, 0)
    opt = optimum(netz, verz, 1)[0]
    b1 = regel_b1(ctx, 1)
    return {"vorlauf": vorlauf, "L0": ctx.L0, "b1": b1.laenge, "opt": opt, "kanten_b1": b1.kanten,
            "anteil": (b1.laenge - ctx.L0) / (opt - ctx.L0), "verhaeltnis": b1.laenge / opt}
