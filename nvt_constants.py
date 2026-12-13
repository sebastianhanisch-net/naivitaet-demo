"""Konstanten: Regler-Grenzen, feste Annahmen, Farben und Presets.

Rechenbudget (DEMO-PLAYBOOK §1c): Die Standardansicht bewertet eine Instanz mit allen Regeln und dem exakten Maßstab. Größte live gerechnete Instanz:
Hub- und Zufallsnetz (46 und 60 Kanten) und Gitter 5×5 (40 Kanten) bei k = 4. Der exakte Maßstab (Verzweigung) braucht dort im Median 50 bis 1340 und
höchstens 2397 Dijkstra-Läufe (Messreihe, README), die Regel „beste Teilmenge der Wegkanten“ höchstens C(|P0|, 4) <= 211 Läufe. Gitter 8×8 (112 Kanten) ist nur eingefroren.
Komplexität am Reglermaximum: Verzweigung O(|P0|^k) Läufe, b2 O(C(|P0|, k)) Läufe, gierig O(k |P0|) Läufe, Betweenness O(n m log n)."""

import nvt_netz as N

K_MIN, K_MAX, DEFAULT_K = 1, 4, 3
SEED_MAX = 999999
TIE_MIN, TIE_MAX, DEFAULT_TIE = 1, 6, 1          # Gleichstands-Seed 1..6 (intern t = 0..5)
DEFAULT_SEED = 47
DEFAULT_FAMILIE = "gitter"
DEFAULT_VARIANTE = "mild"
FAMILIEN = N.FAMILIEN_LIVE
VARIANTEN = ("mild", "stark", "entfernung")
VARIANTEN_TEXT = {
    "mild": "Verzögerung mild (1 bis 10 dazu)",
    "stark": "Verzögerung stark (10 bis 40 dazu)",
    "entfernung": "Entfernung (die Kante fällt weg)",
}
VARIANTEN_KURZ = {"mild": "Verzögerung mild", "stark": "Verzögerung stark", "entfernung": "Entfernung"}

P_MIN, P_MAX, DEFAULT_P = 2, 4, 2                # Experiment 3: Zahl gleich langer Wege
K2_MIN = 1                                       # Experiment 3: k = 1 bis 2p
VORLAUF_MIN, VORLAUF_MAX, DEFAULT_VORLAUF = 0, 50, 0   # Experiment 4: Fahrzeit vor dem Start

HAUPT_FAMILIEN = ("gitter", "hub", "zufall")     # Familien der Hauptmessreihe (je 300 Instanzen je Stärke)
ENTF_FAMILIEN = ("gitter_innen", "zufall", "hub")  # Familien der Entfernungs-Messreihe (je 100 Instanzen)

COLOR_WEG = "#4c78a8"        # unversehrter kürzester Weg
COLOR_STOERUNG = "#d62728"   # gestörte Kanten (rot, gestrichelt)
COLOR_NEUWEG = "#2F6B65"     # kürzester Weg nach der Störung
COLOR_KANTE = "rgba(150,150,150,0.55)"
COLOR_KNOTEN = "#555555"
REGEL_FARBEN = {"d": "#9e9e9e", "c": "#b279a2", "b1": "#e45756", "v": "#f58518", "b2": "#4c78a8", "g0": "#72b7b2", "g": "#2F6B65", "opt": "#222222"}

PRESETS = {
    "Standardfall: Gitter, milde Verzögerung, k = 3": {"fam": "gitter", "var": "mild", "k": 3, "seed": DEFAULT_SEED, "tie": 1},
    "Eine Störung (k = 1): die Wegkante reicht": {"fam": "gitter", "var": "mild", "k": 1, "seed": DEFAULT_SEED, "tie": 1},
    "Hub-Netz: kurzer Weg, Wegteilmenge gleich größte Verzögerung": {"fam": "hub", "var": "stark", "k": 3, "seed": 1, "tie": 1},
    "Starke Verzögerung, k = 4: die Wegteilmenge bleibt weit zurück": {"fam": "gitter", "var": "stark", "k": 4, "seed": 2, "tie": 1},
    "Entfernung, k = 4: Wer trennt das Netz?": {"fam": "gitter_innen", "var": "entfernung", "k": 4, "seed": 3, "tie": 1},
    "Gleich kurze Wege: Die Auswahl hängt am Gleichstands-Seed": {"fam": "gitter", "var": "mild", "k": 4, "seed": 3, "tie": 1},
}
PRESET_HELP = {
    "Standardfall: Gitter, milde Verzögerung, k = 3": "Gitter 5×5, jede gestörte Kante kostet 1 bis 10 dazu, drei Kanten werden gestört. Alle Regeln liegen unter dem Optimum oder auf ihm.",
    "Eine Störung (k = 1): die Wegkante reicht": "Mit nur einer Störung findet die Wegkante mit der größten Einzelwirkung das Optimum: Die Faustregel kostet hier nichts.",
    "Hub-Netz: kurzer Weg, Wegteilmenge gleich größte Verzögerung": "Der kürzeste Weg hat höchstens 3 Kanten, bei k = 3 wählen größte Verzögerung, Einzelwirkung und Wegteilmenge dieselben Kanten.",
    "Starke Verzögerung, k = 4: die Wegteilmenge bleibt weit zurück": "Starke Verzögerung auf dem Gitter: Die Regel gierig mit Neuberechnung erreicht das Optimum, die Wegteilmenge nur einen kleinen Teil.",
    "Entfernung, k = 4: Wer trennt das Netz?": "Gitter 5×5 mit Start und Ziel im Inneren, vier Kanten fallen weg: Das Netz lässt sich trennen. Gierig trennt es, die Wegteilmenge nicht.",
    "Gleich kurze Wege: Die Auswahl hängt am Gleichstands-Seed": "Zwei gleich kurze Wege: Je nach Gleichstands-Seed fällt die Wahl der Regeln anders aus. Die Tabelle in Experiment 6 zeigt alle sechs.",
}
