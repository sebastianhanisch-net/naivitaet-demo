"""Die Regeln („Faustregeln“), mit denen eine Störung gewählt wird, und die Kontrollregel; je Regel eine Funktion.

Alle Regeln wählen höchstens k Kanten und werden danach mit der exakten Weglänge bewertet. Gleichstände entscheidet der Gleichstands-Seed t
(Zufallsstörung der Fahrzeiten bei der Wegwahl, Zufallsziehung bei gleichem Schlüssel), nie die Kantenreihenfolge.

  d   Zufall                    k zufällige Kanten (Mittel über 20 Ziehungen)
  c   Betweenness               die k Kanten mit der größten Betweenness, einmal vor der Störung berechnet (statisch, global)
  b1  größte Verzögerung        von den Kanten des unversehrten kürzesten Weges P0 die k mit der größten Verzögerung (nur bei Verzögerung)
  v   Einzelwirkung             die k Kanten von P0, deren Störung allein den Weg am meisten verlängert
  b2  beste Teilmenge von P0    jede k-Teilmenge der Kanten von P0 mit exakter Reaktion bewertet (keine einfache Faustregel)
  g   gierig                    k-mal die Kante des aktuell kürzesten Weges, die die Weglänge am meisten hebt; Weg danach neu
  g0  gierig, nur Kanten von P0 Kontrollregel: wie g, aber die Kandidaten bleiben die Kanten des unversehrten Weges P0

Läufe sind Dijkstra-Läufe zur Auswahl (ohne die Bewertung der gewählten Menge). Bei c zählt die Betweenness-Rechnung n Quellen-Läufe (Brandes),
getrennt geführt, und wird nicht zu den Dijkstra-Läufen addiert."""

import itertools
from dataclasses import dataclass, field

from nvt_betweenness import schluessel
from nvt_rng import SplitMix64
from nvt_weg import BIG, INF, Zaehler, kuerzester_weg, laenge_unter, stoerung_zu_seed, unendlich_falls_getrennt

REGELN = ("d", "c", "b1", "v", "b2", "g0", "g")                         # Reihenfolge der Treppe (aufsteigend im Mittel), g0 ist die Kontrolle
REGEL_NAMEN = {
    "d": "Zufall",
    "c": "Betweenness",
    "b1": "größte Verzögerung",
    "v": "Einzelwirkung",
    "b2": "beste Teilmenge der Wegkanten",
    "g0": "gierig, nur Kanten des Anfangswegs (Kontrolle)",
    "g": "gierig",
}
REGEL_KURZ = {"d": "Zufall", "c": "Betweenness", "b1": "größte Verzögerung", "v": "Einzelwirkung", "b2": "Wegteilmenge", "g0": "gierig (Anfangsweg)", "g": "gierig"}
_OFFSET = {"d": 5000, "c": 77, "b1": 1000, "v": 2000, "b2": 6000, "g0": 4000, "g": 3000}


@dataclass(frozen=True)
class Wahl:
    """Eine gewählte Störung: Kanten, exakte Weglänge danach, Gleichstand an der Auswahlgrenze, Läufe der Auswahl (None bei c) und Quellen-Läufe (nur c)."""

    kanten: tuple
    laenge: float
    tie: bool
    laeufe: int | None
    quellen: int | None = None


@dataclass
class Kontext:
    """Alles, was die Regeln einer Instanz gemeinsam brauchen. Nur Lesen; die Zwischenspeicher füllen sich beim ersten Gebrauch."""

    netz: object
    verz: tuple
    entfernung: bool
    seed: int
    t: int
    stoerung: list
    L0: int
    weg0: list
    _einzel: dict = field(default_factory=dict)
    _betw: list | None = None

    def rng(self, regel, k=0):
        return SplitMix64(self.seed + _OFFSET[regel] + 7919 * self.t + 104729 * k)

    def bewerte(self, kanten):
        return laenge_unter(self.netz, self.verz, kanten, self.entfernung)

    def zuschlag(self, e):
        return BIG if self.entfernung else self.verz[e]

    def einzelwirkung(self):
        """Weglänge nach einer Störung allein dieser Kante, für jede Kante von P0 (einmal berechnet)."""
        if not self._einzel:
            for e in self.weg0:
                self._einzel[e] = self.bewerte([e])
        return self._einzel

    def betweenness(self):
        if self._betw is None:
            self._betw = schluessel(self.netz)
        return self._betw


def kontext(netz, verz, entfernung, seed, t):
    """Kontext zur Instanz mit Gleichstands-Seed t: Zufallsstörung, unversehrter kürzester Weg P0 (nach dieser Störung) und seine Länge."""
    stoerung = stoerung_zu_seed(netz, seed, t)
    L0, weg0 = kuerzester_weg(netz, [0] * netz.m, stoerung)
    return Kontext(netz, tuple(verz), entfernung, seed, t, stoerung, L0, weg0)


def regel_b1(ctx, k):
    """Größte Verzögerung: von den Kanten von P0 die k mit der größten Verzögerung (Gleichstand: größere Fahrzeit, dann Zufall). Nicht für Entfernung."""
    r = ctx.rng("b1", k)
    kand = sorted(ctx.weg0, key=lambda e: (-ctx.verz[e], -ctx.netz.kosten[e], r.random()))
    schl = lambda e: (ctx.verz[e], ctx.netz.kosten[e])  # noqa: E731
    tie = len(kand) > k and schl(kand[k - 1]) == schl(kand[k])
    wahl = tuple(kand[:k])
    return Wahl(wahl, ctx.bewerte(wahl), tie, 1)


def regel_v(ctx, k):
    """Einzelwirkung: die k Kanten von P0 mit der größten Weglänge nach einer Einzelstörung (Gleichstand: Zufall)."""
    wirkung = ctx.einzelwirkung()
    r = ctx.rng("v", k)
    kand = sorted(ctx.weg0, key=lambda e: (-wirkung[e], r.random()))
    tie = len(kand) > k and wirkung[kand[k - 1]] == wirkung[kand[k]]
    wahl = tuple(kand[:k])
    return Wahl(wahl, ctx.bewerte(wahl), tie, 1 + len(ctx.weg0))


def regel_c(ctx, k):
    """Betweenness: die k Kanten mit dem größten Wert (Gleichstand: Zufall); Gleichstand an der Grenze = k-ter und (k+1)-ter Wert gleich."""
    wert = ctx.betweenness()
    r = ctx.rng("c", k)
    ordnung = sorted(range(ctx.netz.m), key=lambda e: (-wert[e], r.random()))
    tie = k < ctx.netz.m and wert[ordnung[k - 1]] == wert[ordnung[k]]
    wahl = tuple(ordnung[:k])
    return Wahl(wahl, ctx.bewerte(wahl), tie, None, ctx.netz.n)


def regel_b2(ctx, k):
    """Beste Teilmenge der Wegkanten: alle min(k, |P0|)-Teilmengen von P0 exakt bewertet; unter mehreren besten entscheidet der Zufall."""
    kk = min(k, len(ctx.weg0))
    zaehler = Zaehler()
    beste, mengen = -1, []
    for menge in itertools.combinations(ctx.weg0, kk):
        wert = unendlich_falls_getrennt(kuerzester_weg(ctx.netz, _extra(ctx, menge), None, zaehler)[0])
        if wert > beste:
            beste, mengen = wert, [menge]
        elif wert == beste:
            mengen.append(menge)
    wahl = mengen[ctx.rng("b2", k).below(len(mengen))]
    return Wahl(tuple(wahl), beste, False, 1 + zaehler.n)


def _extra(ctx, kanten):
    extra = [0] * ctx.netz.m
    for e in kanten:
        extra[e] = ctx.zuschlag(e)
    return extra


def gierig_folge(ctx, kmax, anfangsweg=False):
    """Gierige Auswahl bis kmax Kanten. Rückgabe (Kanten in Wahlreihenfolge, Gleichstand je Schritt, Dijkstra-Läufe bis einschließlich Schritt j).

    anfangsweg=False (Regel g): Kandidaten sind die Kanten des aktuell kürzesten Weges (nach den bisherigen Störungen), der Weg wird nach jedem Schritt neu bestimmt.
    anfangsweg=True (Kontrolle g0): Kandidaten sind immer die noch nicht gestörten Kanten des unversehrten Weges P0. Beide bewerten jeden Kandidaten exakt."""
    r = ctx.rng("g0" if anfangsweg else "g")
    zaehler = Zaehler()
    extra = [0] * ctx.netz.m
    wahl, ties, laeufe = [], [], []
    getrennt = False
    for _ in range(kmax):
        if getrennt:
            break
        if anfangsweg:
            kand = [e for e in ctx.weg0 if extra[e] == 0]
        else:
            weg = kuerzester_weg(ctx.netz, extra, ctx.stoerung, zaehler)[1]
            kand = [e for e in weg if extra[e] == 0]
        if not kand:
            break
        werte = []
        for e in kand:
            extra[e] = ctx.zuschlag(e)
            werte.append(unendlich_falls_getrennt(kuerzester_weg(ctx.netz, extra, None, zaehler)[0]))
            extra[e] = 0
        beste = max(werte)
        gleich = [i for i, w in enumerate(werte) if w == beste]
        i = gleich[r.below(len(gleich))] if len(gleich) > 1 else gleich[0]
        extra[kand[i]] = ctx.zuschlag(kand[i])
        wahl.append(kand[i])
        ties.append(len(gleich) > 1)
        laeufe.append(zaehler.n)
        getrennt = beste == INF
    return wahl, ties, laeufe


def regel_g(ctx, k, folge=None, anfangsweg=False):
    """Gierig (oder, mit anfangsweg=True, die Kontrollregel g0): die ersten k Schritte der gierigen Folge. `folge` darf eine für kmax >= k berechnete Folge sein."""
    wahl, ties, laeufe = folge if folge is not None else gierig_folge(ctx, k, anfangsweg)
    kanten = tuple(wahl[:k])
    schritte = min(k, len(wahl))
    return Wahl(kanten, ctx.bewerte(kanten), any(ties[:k]), laeufe[schritte - 1] if schritte else 0)


def regel_d(ctx, k, ziehungen=20):
    """Zufall: Weglängen nach `ziehungen` Ziehungen von k verschiedenen Kanten (Liste; der Mittelwert ist die Kennzahl der Regel)."""
    r = ctx.rng("d", k)
    laengen = []
    for _ in range(ziehungen):
        ids = list(range(ctx.netz.m))
        r.shuffle(ids)
        laengen.append(ctx.bewerte(ids[:k]))
    return laengen
