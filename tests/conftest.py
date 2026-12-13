"""Gemeinsame Hilfen: kleine Netze von Hand und kleine Zufallsnetze, an denen jede Einheit geprüft wird (DEMO-PLAYBOOK §1b)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import pytest  # noqa: E402

from nvt_netz import Netz  # noqa: E402
from nvt_rng import SplitMix64  # noqa: E402


def netz_aus(kanten, s, t, name="test"):
    """Netz aus Kanten (u, v, Fahrzeit, Verzögerung); Rückgabe (Netz, Verzögerung je Kante)."""
    n = 1 + max(max(u, v) for u, v, _, _ in kanten)
    return Netz(n, [(u, v) for u, v, _, _ in kanten], [c for _, _, c, _ in kanten], s, t, name), tuple(d for _, _, _, d in kanten)


def parallele_wege(paare, verz):
    """Kantendisjunkte Wege Start (0) zu Ziel (1) mit je zwei Kanten (Fahrzeitpaar je Weg), Verzögerung verz je Kante."""
    kanten = []
    for i, (a, b) in enumerate(paare):
        kanten += [(0, 2 + i, a, verz), (2 + i, 1, b, verz)]
    return netz_aus(kanten, 0, 1, "parallel")


def zufallsnetz_klein(rng, n=8, m=14, cmax=10, dlo=1, dhi=10):
    """Zusammenhängendes Zufallsnetz mit n Knoten und m Kanten (Spannbaum plus Zusatzkanten); Start und Ziel sind die zwei Endknoten einer Zufallsfolge."""
    perm = list(range(n))
    rng.shuffle(perm)
    vorhanden, paare = set(), []
    for i in range(1, n):
        u, v = perm[i], perm[rng.below(i)]
        vorhanden.add((min(u, v), max(u, v)))
        paare.append((min(u, v), max(u, v)))
    while len(paare) < m:
        u, v = rng.below(n), rng.below(n)
        if u == v or (min(u, v), max(u, v)) in vorhanden:
            continue
        vorhanden.add((min(u, v), max(u, v)))
        paare.append((min(u, v), max(u, v)))
    kanten = [(u, v, 1 + rng.below(cmax), dlo + rng.below(dhi - dlo + 1)) for u, v in paare]
    return netz_aus(kanten, perm[0], perm[n - 1], "zufall_klein")


@pytest.fixture
def raute():
    """Raute mit Umweg (Handbeispiel H3): Weg s-a-b-t, Länge 3; die Umwege a-x-b und b-y-z-t."""
    kanten = [(0, 1, 1, 4), (1, 2, 1, 10), (2, 3, 1, 6), (1, 4, 1, 1), (4, 2, 1, 1), (2, 5, 3, 1), (5, 6, 3, 1), (6, 3, 3, 1)]
    return netz_aus(kanten, 0, 3, "raute")


@pytest.fixture
def zwei_wege():
    return parallele_wege([(5, 5), (5, 5)], 10)


@pytest.fixture
def kleine_netze():
    """40 Zufallsnetze mit 7 bis 8 Knoten (feste Zufalls-Seeds); die Hälfte mit starken Verzögerungen."""
    netze = []
    for i in range(40):
        rng = SplitMix64(2_026_121_300 + i)
        netze.append(zufallsnetz_klein(rng, 8 if i % 2 else 7, 13 if i % 2 else 11, 10, 10 if i % 2 else 1, 40 if i % 2 else 10))
    return netze
