"""Erzeugt die eingefrorenen Messreihen der Demo (daten/*.json) und prüft sie mit --check.

ENTSCHEIDUNGSREGELN, vor dem ersten Messlauf geschrieben (Stand 2026-12-13; die Zahlen des Plans sind Erwartungen aus einem anderen Generator):

(1) Blöcke und Zufalls-Seeds (je Verzögerungsstärke getrennte Zufalls-Seeds; mild und stark teilen also keine Netze):
    haupt          Verzögerung, Familien gitter, hub, zufall; mild und stark; je Zelle 300 Instanzen; k = 1..4; Gleichstands-Seeds t = 0..5
                   Zufalls-Seed = 8_100_000 + 100_000 * Stärke + 10_000 * Familie + idx   (Stärke mild 0, stark 1; Familie 0, 1, 2 in der Reihenfolge oben)
    wiederholung   dasselbe mit der Basis 8_600_000, ein Gleichstands-Seed (t = 0): prüft, dass die Aussagen nicht an den Instanzen des Hauptblocks hängen
    gitter8        Gitter 8×8 (112 Kanten), Verzögerung mild und stark, je Zelle 100 Instanzen, Basis 8_800_000, t = 0
    entfernung     Familien gitter_innen, zufall, hub; je 100 Instanzen; dieselben Instanzen mit Entfernung (t = 0..3), mild und stark (t = 0);
                   Zufalls-Seed = 8_300_000 + 10_000 * Familie + idx
    skala          Fahrzeiten 1 bis cmax mit cmax = 3, 10, 100 (Verzögerung mild 1..cmax, stark cmax..4 cmax); Familien gitter und zufall; 100 Instanzen;
                   Zufalls-Seed = 8_400_000 + 100_000 * cmax-Index + 10_000 * Familie + 1_000 * Stärke + idx; t = 0
(2) Maße: Anteil = Summe der Zuwächse der Regel durch Summe der Zuwächse des Optimums über die Instanzen einer Zelle (Zuwachs = Länge nach Störung minus
    Länge ohne Störung); Treffer = Länge gleich Optimum; Läufe = Dijkstra-Läufe zur Auswahl. Zähler und Nenner stehen bei jeder Zahl.
(3) Was die Kernbotschaft stützt, bevor sie geschrieben wird (jede Bedingung wird an den Messzahlen geprüft, die Botschaft folgt der Messung, nicht umgekehrt):
    K1  k = 1: v, g und b2 treffen das Optimum in allen Instanzen (Satz, kein Messbefund), sonst ist der Code falsch.
    K2  Rangfolge der gepoolten Anteile c < b1 < v < b2 < g in allen 6 Zellen (Stärke mal k = 2..4) im Hauptblock UND in der Wiederholung;
        gilt sie nicht überall, steht die Ausnahme im selben Satz wie die Rangfolge.
    K3  g liegt über b2 in allen 6 Zellen, und g ist je Instanz häufiger länger als kürzer als b2.
    K4  Kandidatenmenge (Leser B, Befund A1): g0 (gierig, nur Kanten des Anfangswegs) liegt höchstens 0,03 von b2 entfernt und g mindestens 0,10 über g0, jeweils in
        allen 6 Zellen; nur dann heißt es „die Lücke kommt von der Kandidatenmenge“, sonst steht die Lücke ohne Ursache da.
    K5  Hub-Netz: Sobald |P0| <= k, gilt b1 = b2 je Instanz (Satz) und im Mittel ist g besser als b2.
    K6  Gleichstand: Spannweite des gepoolten Anteils einer Regel über die 6 Gleichstands-Seeds höchstens 0,03 und dieselbe Rangfolge (K2) unter jedem Seed.
    K7  Entfernung bei k < λ liegt höchstens 0,05 von der starken Verzögerung (Anteil, gepoolt, Zellen mit mindestens 30 Instanzen); sonst „ähnlich“ streichen.
    K8  Entfernung bei k = λ = 2: b2 und v trennen nie (Satz aus dem Schnittargument), im Test an allen Instanzen geprüft.
    K9  Das Optimum ist billig: nur als Zahl je Familie und k (Median, Maximum der Dijkstra-Läufe), kein Urteilswort.
    K10 Kostenspannweite: Rangfolge c < b1 < v < b2 < g in allen Zeilen (Spannweite mal Stärke mal k = 2..4), sonst Ausnahme nennen.

Aufruf (im Demo-Ordner):
    nvt_make_tables.py messen <block> [...]     rechnet den Block neu und schreibt daten/<block>.json (Blöcke: haupt wiederholung gitter8 entfernung skala)
    nvt_make_tables.py --check [<block> ...]    rechnet die ersten Instanzen jeder Zelle nach und vergleicht (ganze Zahlen exakt)
    nvt_make_tables.py --check --alle [<block>] rechnet den ganzen Block nach (Minuten)
Zeiten werden nicht gemessen und nicht geprüft."""

import json
import os
import sys
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
WURZEL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WURZEL))

import nvt_algorithm as A  # noqa: E402
import nvt_netz as N  # noqa: E402
from nvt_weg import INF  # noqa: E402

DATEN = WURZEL / "daten"
KS = (1, 2, 3, 4)
REGELN_L = ("b1", "v", "c", "b2", "g0", "g")
FAM_HAUPT = ("gitter", "hub", "zufall")
FAM_ENTF = ("gitter_innen", "zufall", "hub")
STAERKEN = ("mild", "stark")
CMAXS = (3, 10, 100)
N_CHECK = 6          # Instanzen je Zelle für --check ohne --alle


def seeds_haupt(basis, f, s, n):
    return [basis + 100_000 * s + 10_000 * FAM_HAUPT.index(f) + i for i in range(n)]


def seeds_gitter8(s, n):
    return [8_800_000 + 100_000 * s + i for i in range(n)]


def seeds_entf(f, n):
    return [8_300_000 + 10_000 * FAM_ENTF.index(f) + i for i in range(n)]


def seeds_skala(ci, f, s, n):
    return [8_400_000 + 100_000 * ci + 10_000 * ("gitter", "zufall").index(f) + 1_000 * s + i for i in range(n)]


def _z(x):
    return None if x == INF else int(x)


def aufzeichnen(fam, variante, seeds, cmax, ts):
    """Eine Zelle: alle Instanzen (Zufalls-Seeds), alle k, Gleichstands-Seeds ts. Spaltenweise Listen, Länge INF als None."""
    entf = variante == "entfernung"
    regeln = [r for r in REGELN_L if not (entf and r == "b1")]
    z = {"seeds": list(seeds), "L0": [], "wl": [], "np": [], "m": [], "lam": [], "k": {}}
    for k in KS:
        z["k"][str(k)] = {"opt": [], "bb": [], "L": {r: [[] for _ in ts] for r in regeln}, "tie": {r: [] for r in regeln},
                          "lauf": {r: [] for r in regeln if r != "c"}, "d_mittel": [], "d_getrennt": []}
    for seed in seeds:
        ins = N.instanz(fam, seed, cmax)
        e = A.bewerte_instanz(ins.netz, ins.verzoegerung(variante), entf, seed, KS, ts)
        z["L0"].append(e["L0"])
        z["wl"].append(e["wl"])
        z["np"].append(e["npaths"])
        z["m"].append(ins.netz.m)
        z["lam"].append(N.kantenzusammenhang(ins.netz) if entf else None)
        for k in KS:
            zk = z["k"][str(k)]
            zk["opt"].append(_z(e["opt"][k][0]))
            zk["bb"].append(e["opt"][k][2])
            for r in regeln:
                for i, t in enumerate(ts):
                    zk["L"][r][i].append(_z(e["regeln"][t][k][r].laenge))
                w0 = e["regeln"][ts[0]][k][r]
                zk["tie"][r].append(int(w0.tie))
                if r != "c":
                    zk["lauf"][r].append(w0.laeufe)
            d = e["regeln"][ts[0]][k]["d"]
            zk["d_getrennt"].append(sum(1 for x in d if x == INF))
            zk["d_mittel"].append(None if INF in d else round(sum(d) / len(d), 6))
    return z


def block_haupt(basis, n, ts):
    return {"zellen": {f"{f}|{st}": aufzeichnen(f, st, seeds_haupt(basis, f, si, n), 10, ts) for f in FAM_HAUPT for si, st in enumerate(STAERKEN)}}


def block_gitter8(n, ts):
    return {"zellen": {f"gitter8|{st}": aufzeichnen("gitter8", st, seeds_gitter8(si, n), 10, ts) for si, st in enumerate(STAERKEN)}}


def block_entfernung(n):
    zellen = {}
    for f in FAM_ENTF:
        sd = seeds_entf(f, n)
        zellen[f"{f}|entfernung"] = aufzeichnen(f, "entfernung", sd, 10, (0, 1, 2, 3))
        zellen[f"{f}|mild"] = aufzeichnen(f, "mild", sd, 10, (0,))
        zellen[f"{f}|stark"] = aufzeichnen(f, "stark", sd, 10, (0,))
    return {"zellen": zellen}


def block_skala(n):
    zellen = {}
    for ci, cmax in enumerate(CMAXS):
        for f in ("gitter", "zufall"):
            for si, st in enumerate(STAERKEN):
                zellen[f"{cmax}|{f}|{st}"] = aufzeichnen(f, st, seeds_skala(ci, f, si, n), cmax, (0,))
    return {"zellen": zellen}


def erzeuge(block):
    if block == "haupt":
        return {"meta": {"block": block, "n": 300, "ts": 6, "basis": 8_100_000}, **block_haupt(8_100_000, 300, tuple(range(6)))}
    if block == "wiederholung":
        return {"meta": {"block": block, "n": 300, "ts": 1, "basis": 8_600_000}, **block_haupt(8_600_000, 300, (0,))}
    if block == "gitter8":
        return {"meta": {"block": block, "n": 100, "ts": 1, "basis": 8_800_000}, **block_gitter8(100, (0,))}
    if block == "entfernung":
        return {"meta": {"block": block, "n": 100, "ts": 4, "basis": 8_300_000}, **block_entfernung(100)}
    if block == "skala":
        return {"meta": {"block": block, "n": 100, "ts": 1, "basis": 8_400_000}, **block_skala(100)}
    raise SystemExit(f"unbekannter Block {block}")


BLOECKE = ("haupt", "wiederholung", "gitter8", "entfernung", "skala")


def schreibe(block):
    daten = erzeuge(block)
    DATEN.mkdir(exist_ok=True)
    pfad = DATEN / f"{block}.json"
    pfad.write_text(json.dumps(daten, separators=(",", ":"), ensure_ascii=False), encoding="utf-8")
    print(f"{block}: {len(daten['zellen'])} Zellen, {pfad.stat().st_size // 1024} KiB")


def _vergleiche(soll, ist, pfad, fehler, nur_erste):
    if isinstance(soll, dict):
        for key in soll:
            if key not in ist:
                fehler.append(f"{pfad}/{key}: fehlt")
                continue
            _vergleiche(soll[key], ist[key], f"{pfad}/{key}", fehler, nur_erste)
    elif isinstance(soll, list):
        if soll and isinstance(soll[0], list):          # Gleichstands-Seeds: Liste von Spalten
            for i, (a, b) in enumerate(zip(soll, ist)):
                _vergleiche(a, b, f"{pfad}[{i}]", fehler, nur_erste)
        else:
            teil = soll[:nur_erste]
            if teil != ist[:nur_erste] and not all((a == b) or (isinstance(a, float) and abs(a - b) < 1e-9) for a, b in zip(teil, ist)):
                fehler.append(f"{pfad}: Abweichung in den ersten {nur_erste}")
    elif soll != ist:
        fehler.append(f"{pfad}: {soll} gegen {ist}")


def pruefe(block, alle):
    pfad = DATEN / f"{block}.json"
    soll = json.loads(pfad.read_text(encoding="utf-8"))
    fehler = []
    for schluessel, z in soll["zellen"].items():
        n = len(z["seeds"]) if alle else N_CHECK
        teil = z["seeds"][:n]
        ts = tuple(range(len(next(iter(z["k"]["1"]["L"].values())))))
        if block == "skala":
            cmax, fam, var = schluessel.split("|")
            ist = aufzeichnen(fam, var, teil, int(cmax), ts)
        else:
            fam, var = schluessel.split("|")
            ist = aufzeichnen(fam, var, teil, 10, ts)
        _vergleiche({k: v for k, v in z.items() if k != "seeds"}, {k: v for k, v in ist.items() if k != "seeds"}, schluessel, fehler, n)
    print(f"{block}: {len(soll['zellen'])} Zellen geprüft ({'alle' if alle else N_CHECK} Instanzen je Zelle), {len(fehler)} Abweichungen")
    for f in fehler[:20]:
        print("  ", f)
    return not fehler


def main(argv):
    if len(argv) >= 2 and argv[1] == "messen":
        for b in argv[2:] or BLOECKE:
            schreibe(b)
        return 0
    if len(argv) >= 2 and argv[1] == "--check":
        alle = "--alle" in argv
        namen = [a for a in argv[2:] if not a.startswith("--")] or BLOECKE
        return 0 if all([pruefe(b, alle) for b in namen]) else 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
