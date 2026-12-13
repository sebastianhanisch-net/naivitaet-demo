"""Zusammensetzen der Einheiten: eine Instanz mit allen Regeln und dem exakten Maßstab bewerten. Keine eigene Regel, nur Aufrufe in der richtigen Reihenfolge.

Ergebnis von bewerte_instanz:
  L0, wl, npaths     Länge und Kantenzahl des unversehrten kürzesten Weges (Gleichstands-Seed 0), Zahl der kürzesten Wege
  opt[k]             (Länge, eine optimale Menge, Dijkstra-Läufe der Verzweigung)
  regeln[t][k][regel] Wahl der Regel (siehe nvt_regeln.Wahl); bei "d" die Liste der Weglängen der Ziehungen"""

from nvt_angriff import optimum
from nvt_regeln import gierig_folge, kontext, regel_b1, regel_b2, regel_c, regel_d, regel_g, regel_v
from nvt_weg import Zaehler, zahl_kuerzester_wege


def regeln_der_variante(entfernung):
    """Die größte Verzögerung gibt es nur bei der Verzögerung; bei der Entfernung ist jede Kante gleich „verzögert“ (unendlich)."""
    return ("d", "c", "v", "b2", "g0", "g") if entfernung else ("d", "c", "b1", "v", "b2", "g0", "g")


def bewerte_instanz(netz, verz, entfernung, seed, ks=(1, 2, 3, 4), ts=(0,), mit_opt=True):
    """Alle Regeln für alle k in ks und alle Gleichstands-Seeds t in ts, dazu der exakte Maßstab (Verzweigung) je k."""
    kmax = max(ks)
    erg = {"regeln": {}, "opt": {}}
    for t in ts:
        ctx = kontext(netz, verz, entfernung, seed, t)
        if t == ts[0]:
            erg["L0"], erg["wl"], erg["npaths"] = ctx.L0, len(ctx.weg0), zahl_kuerzester_wege(netz)
        folge_g = gierig_folge(ctx, kmax)
        folge_g0 = gierig_folge(ctx, kmax, anfangsweg=True)
        je_k = {}
        for k in ks:
            r = {"c": regel_c(ctx, k), "v": regel_v(ctx, k), "b2": regel_b2(ctx, k),
                 "g": regel_g(ctx, k, folge_g), "g0": regel_g(ctx, k, folge_g0, True), "d": regel_d(ctx, k)}
            if not entfernung:
                r["b1"] = regel_b1(ctx, k)
            je_k[k] = r
        erg["regeln"][t] = je_k
    if mit_opt:
        for k in ks:
            z = Zaehler()
            laenge, menge = optimum(netz, verz, k, entfernung, None, z)
            erg["opt"][k] = (laenge, menge, z.n)
    return erg
