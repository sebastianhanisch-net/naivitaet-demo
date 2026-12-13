"""Straßennetze der Demo: Gitter, Hub-Netz, Zufallsnetz (alle erfunden), Kosten und Verzögerungen nach Zufalls-Seed.

Eine Instanz ist ein ungerichtetes Netz mit ganzzahligen Fahrzeiten je Kante, einem Start s und einem Ziel t, dazu je Kante eine Verzögerung für die
Variante „mild“ (1 bis cmax) und für die Variante „stark“ (cmax bis 4 mal cmax). Netz, milde und starke Verzögerungen kommen nacheinander aus demselben
SplitMix64-Strom einer Zufalls-Seed; wer nur eine Variante braucht, bekommt trotzdem dasselbe Netz."""

from dataclasses import dataclass

from nvt_rng import SplitMix64

CMAX = 10                      # Fahrzeiten 1 bis CMAX (Voreinstellung)
HUB_ANZAHL, HUB_SPEICHEN, HUB_ZUSATZ = 4, 16, 8

# Familie -> (Schlüssel, Beschriftung mit Kantenzahl und Kostenspannweite). Die Kantenzahlen stehen im Test gegen die Netze.
FAMILIEN = {
    "gitter": "Gitter 5×5 (40 Kanten, Fahrzeit 1 bis 10, Start und Ziel in den Ecken)",
    "gitter_innen": "Gitter 5×5 innen (40 Kanten, Fahrzeit 1 bis 10, Start und Ziel im Inneren)",
    "hub": "Hub-Netz (46 Kanten: 4 Hubs untereinander verbunden mit Fahrzeit 1 bis 3, 16 Speichen an je zwei Hubs mit 3 bis 10, 8 Speiche-Speiche-Kanten mit 2 bis 10)",
    "zufall": "Zufallsnetz 30/60 (60 Kanten, Fahrzeit 1 bis 10, 30 Knoten)",
    "gitter8": "Gitter 8×8 (112 Kanten, Fahrzeit 1 bis 10, Start und Ziel in den Ecken)",
}
FAMILIEN_KURZ = {"gitter": "Gitter 5×5", "gitter_innen": "Gitter 5×5 innen", "hub": "Hub-Netz", "zufall": "Zufallsnetz 30/60", "gitter8": "Gitter 8×8"}
KANTENZAHL = {"gitter": 40, "gitter_innen": 40, "hub": 46, "zufall": 60, "gitter8": 112}
# Familien, die die App live rechnet (Gitter 8×8 ist nur eingefroren)
FAMILIEN_LIVE = ("gitter", "hub", "zufall", "gitter_innen")


class Netz:
    """Ungerichtetes Netz: Kanten als Knotenpaare, Fahrzeit je Kante, Start s und Ziel t. Nach dem Bau nicht mehr verändert."""

    def __init__(self, n, kanten, kosten, s, t, name=""):
        self.n = n
        self.kanten = tuple(tuple(k) for k in kanten)
        self.kosten = tuple(kosten)
        self.s = s
        self.t = t
        self.name = name
        self.m = len(self.kanten)
        adj = [[] for _ in range(n)]
        for i, (u, v) in enumerate(self.kanten):
            adj[u].append((v, i))
            adj[v].append((u, i))
        self.adj = tuple(tuple(a) for a in adj)

    def mit_kosten(self, kosten, s=None, t=None):
        return Netz(self.n, self.kanten, kosten, self.s if s is None else s, self.t if t is None else t, self.name)


@dataclass(frozen=True)
class Instanz:
    netz: Netz
    verz_mild: tuple
    verz_stark: tuple

    def verzoegerung(self, variante):
        """Verzögerung je Kante für 'mild' oder 'stark'; bei 'entfernung' gibt es keine (die Kante fällt weg)."""
        if variante == "mild":
            return self.verz_mild
        if variante == "stark":
            return self.verz_stark
        return tuple(0 for _ in range(self.netz.m))


def _randint(rng, lo, hi):
    return lo + rng.below(hi - lo + 1)


def _kosten(rng, m, cmax):
    return [_randint(rng, 1, cmax) for _ in range(m)]


def gitter(zeilen, spalten, rng, cmax=CMAX, s=None, t=None):
    """Gitter mit Fahrzeiten 1 bis cmax. Start und Ziel: die Ecken, sonst die angegebenen Knoten."""
    n = zeilen * spalten
    kanten = []
    for i in range(zeilen):
        for j in range(spalten):
            u = i * spalten + j
            if j + 1 < spalten:
                kanten.append((u, u + 1))
            if i + 1 < zeilen:
                kanten.append((u, u + spalten))
    return Netz(n, kanten, _kosten(rng, len(kanten), cmax), 0 if s is None else s, n - 1 if t is None else t, f"gitter{zeilen}x{spalten}")


def _fernes_paar(n, kanten, rng):
    """Zwei Knoten mit großem Abstand in Kanten: von einem zufälligen Knoten zum fernsten, von dort zum fernsten (Gleichstand: größte Nummer)."""
    adj = [[] for _ in range(n)]
    for u, v in kanten:
        adj[u].append(v)
        adj[v].append(u)

    def breit(a):
        d = [-1] * n
        d[a] = 0
        warte = [a]
        for x in warte:
            for y in adj[x]:
                if d[y] < 0:
                    d[y] = d[x] + 1
                    warte.append(y)
        return d

    d0 = breit(rng.below(n))
    a = max(range(n), key=lambda i: (d0[i], i))
    da = breit(a)
    b = max(range(n), key=lambda i: (da[i], i))
    return a, b


def zufallsnetz(n, m, rng, cmax=CMAX):
    """Zusammenhängendes Zufallsnetz: zuerst ein zufälliger Spannbaum, dann zufällige weitere Kanten bis m; Start und Ziel weit auseinander."""
    perm = list(range(n))
    rng.shuffle(perm)
    vorhanden = set()
    kanten = []
    for i in range(1, n):
        u, v = perm[i], perm[rng.below(i)]
        paar = (min(u, v), max(u, v))
        vorhanden.add(paar)
        kanten.append(paar)
    while len(kanten) < m:
        u, v = rng.below(n), rng.below(n)
        if u == v:
            continue
        paar = (min(u, v), max(u, v))
        if paar in vorhanden:
            continue
        vorhanden.add(paar)
        kanten.append(paar)
    kosten = _kosten(rng, len(kanten), cmax)
    s, t = _fernes_paar(n, kanten, rng)
    return Netz(n, kanten, kosten, s, t, f"zufall{n}_{m}")


def hub_netz(rng, hubs=HUB_ANZAHL, speichen=HUB_SPEICHEN, zusatz=HUB_ZUSATZ):
    """Hub-Netz: alle Hubs untereinander (Fahrzeit 1 bis 3), jede Speiche an zwei Hubs (3 bis 10), dazu zusatz Speiche-Speiche-Kanten (2 bis 10).
    Start und Ziel sind zwei Speichen ohne gemeinsamen Hub (soweit in 1000 Ziehungen gefunden)."""
    kanten, kosten, vorhanden = [], [], set()

    def neu(u, v, lo, hi):
        paar = (min(u, v), max(u, v))
        if paar[0] == paar[1] or paar in vorhanden:
            return False
        vorhanden.add(paar)
        kanten.append(paar)
        kosten.append(_randint(rng, lo, hi))
        return True

    for i in range(hubs):
        for j in range(i + 1, hubs):
            neu(i, j, 1, 3)
    anschluss = []
    for sp in range(speichen):
        ids = list(range(hubs))
        rng.shuffle(ids)
        zwei = ids[:2]
        anschluss.append(set(zwei))
        for h in zwei:
            neu(hubs + sp, h, 3, 10)
    erzeugt = 0
    while erzeugt < zusatz:
        if neu(hubs + rng.below(speichen), hubs + rng.below(speichen), 2, 10):
            erzeugt += 1
    a = b = 0
    for _ in range(1000):
        a, b = rng.below(speichen), rng.below(speichen)
        if a != b and not (anschluss[a] & anschluss[b]):
            break
    return Netz(hubs + speichen, kanten, kosten, hubs + a, hubs + b, "hub")


def netz_der_familie(familie, rng, cmax=CMAX):
    if familie == "gitter":
        return gitter(5, 5, rng, cmax)
    if familie == "gitter_innen":
        return gitter(5, 5, rng, cmax, s=6, t=18)
    if familie == "gitter8":
        return gitter(8, 8, rng, cmax)
    if familie == "zufall":
        return zufallsnetz(30, 60, rng, cmax)
    if familie == "hub":
        return hub_netz(rng)
    raise ValueError(f"unbekannte Familie {familie}")


def instanz(familie, seed, cmax=CMAX):
    """Instanz der Familie zu einer Zufalls-Seed: Netz, dann milde Verzögerungen (1 bis cmax), dann starke (cmax bis 4 mal cmax)."""
    rng = SplitMix64(seed)
    netz = netz_der_familie(familie, rng, cmax)
    mild = tuple(_randint(rng, 1, cmax) for _ in range(netz.m))
    stark = tuple(_randint(rng, cmax, 4 * cmax) for _ in range(netz.m))
    return Instanz(netz, mild, stark)


def kantenzusammenhang(netz):
    """Kleinste Zahl von Kanten, deren Entfernen s und t trennt (ganzzahliger Maximalfluss mit Kapazität 1 je Richtung, Erweiterungswege).
    Gilt für ungerichtete Netze ohne Mehrfachkanten."""
    kap = {}
    nachbarn = [[] for _ in range(netz.n)]
    for u, v in netz.kanten:
        kap[(u, v)] = kap.get((u, v), 0) + 1
        kap[(v, u)] = kap.get((v, u), 0) + 1
        nachbarn[u].append(v)
        nachbarn[v].append(u)
    fluss = 0
    while True:
        vor = {netz.s: None}
        warte = [netz.s]
        for x in warte:
            for y in nachbarn[x]:
                if y not in vor and kap[(x, y)] > 0:
                    vor[y] = x
                    warte.append(y)
        if netz.t not in vor:
            return fluss
        y = netz.t
        while vor[y] is not None:
            x = vor[y]
            kap[(x, y)] -= 1
            kap[(y, x)] += 1
            y = x
        fluss += 1
