"""Kennzahlen der Instanz, Tabellen der Messreihen und alle Verdikte der App (reine Funktionen: Verdikt = (Art, Text)).

Die Verdikte zählen aus den Zeilen, die sie bekommen, und nennen Zähler, Nenner und Bedingung im Text. Zahlen erscheinen mit Dezimalkomma."""

from dataclasses import dataclass

import nvt_algorithm as A
import nvt_auswertung as W
import nvt_constants as C
import nvt_netz as N
from nvt_regeln import REGEL_KURZ, kontext
from nvt_weg import INF, extra_der_menge, kuerzester_weg, unendlich_falls_getrennt

TREPPE = ("c", "b1", "v", "b2", "g")        # die Regeln der Treppe, aufsteigend im Mittel; g0 ist die Kontrolle, d der Zufall


def zahl(x, stellen=2):
    """Zahl mit Dezimalkomma; unendlich als ∞."""
    if x == INF:
        return "∞"
    return f"{x:.{stellen}f}".replace(".", ",")


def ganz(x):
    """Zahl mit Punkt als Tausendertrenner und Komma als Dezimalzeichen; eine ganze Zahl ohne Nachkommastelle, ein Median zwischen zwei ganzen Zahlen mit einer (…,5)."""
    if float(x) != int(x):
        return f"{x:,.1f}".replace(",", "§").replace(".", ",").replace("§", ".")
    return f"{int(x):,}".replace(",", ".")


# ----------------------------------------------------------------------------------------------------------------------------- Instanz

@dataclass(frozen=True)
class Settings:
    familie: str = C.DEFAULT_FAMILIE
    variante: str = C.DEFAULT_VARIANTE
    k: int = C.DEFAULT_K
    seed: int = C.DEFAULT_SEED
    tie: int = C.DEFAULT_TIE


@dataclass(frozen=True)
class Zeile:
    regel: str
    name: str
    kanten: tuple
    laenge: float             # bei "d": Mittel über die Ziehungen (INF, wenn eine Ziehung trennt)
    zuwachs: float
    anteil: float | None      # None: Zuwachs des Optimums ist 0 oder unendlich
    treffer: bool
    laeufe: int | None
    quellen: int | None
    tie: bool | None


@dataclass(frozen=True)
class Analyse:
    settings: Settings
    ins: N.Instanz
    L0: int
    opt: float
    opt_menge: tuple
    opt_laeufe: int
    wl: int
    npaths: int
    lam: int
    zeilen: tuple
    zufall_getrennt: int


def anteil_der_instanz(laenge, L0, opt):
    """Zuwachs der Regel durch Zuwachs des Optimums; None, wenn das Optimum nichts verlängert (Zuwachs 0) oder das Netz trennt (unendlich)."""
    if opt == INF or opt <= L0:
        return None
    return (laenge - L0) / (opt - L0)


def regeln_in_reihenfolge(entfernung):
    return [r for r in ("d", "c", "b1", "v", "b2", "g0", "g") if not (entfernung and r == "b1")]


def analyse(settings: Settings) -> Analyse:
    """Eine Instanz mit allen Regeln und dem exakten Maßstab (Gleichstands-Seed tie)."""
    ins = N.instanz(settings.familie, settings.seed)
    entf = settings.variante == "entfernung"
    t = settings.tie - 1
    k = settings.k
    e = A.bewerte_instanz(ins.netz, ins.verzoegerung(settings.variante), entf, settings.seed, (k,), (t,))
    opt, menge, lauf = e["opt"][k]
    L0 = e["L0"]
    wahlen = e["regeln"][t][k]
    zufall = wahlen["d"]
    ok = [x for x in zufall if x != INF]
    zeilen = []
    for r in regeln_in_reihenfolge(entf):
        if r == "d":
            mittel = sum(ok) / len(ok) if len(ok) == len(zufall) else INF
            zeilen.append(Zeile("d", REGEL_KURZ["d"], (), mittel, mittel - L0 if mittel != INF else INF,
                                anteil_der_instanz(mittel, L0, opt), False, None, None, None))
            continue
        w = wahlen[r]
        zeilen.append(Zeile(r, REGEL_KURZ[r], w.kanten, w.laenge, w.laenge - L0 if w.laenge != INF else INF, anteil_der_instanz(w.laenge, L0, opt),
                            w.laenge == opt, w.laeufe, w.quellen, w.tie))
    return Analyse(settings, ins, L0, opt, menge, lauf, e["wl"], e["npaths"], N.kantenzusammenhang(ins.netz), tuple(zeilen), len(zufall) - len(ok))


def zeile_von(a: Analyse, regel):
    return next(z for z in a.zeilen if z.regel == regel)


def bild_daten(a: Analyse, regel):
    """(unversehrter Weg, gestörte Kanten, Weg nach der Störung oder None, wenn das Netz getrennt ist) für die Abbildung; regel 'opt' zeigt eine optimale Menge."""
    s = a.settings
    entf = s.variante == "entfernung"
    netz = a.ins.netz
    verz = a.ins.verzoegerung(s.variante)
    ctx = kontext(netz, verz, entf, s.seed, s.tie - 1)
    kanten = a.opt_menge if regel == "opt" else zeile_von(a, regel).kanten
    laenge, weg = kuerzester_weg(netz, extra_der_menge(netz, verz, kanten, entf), ctx.stoerung)
    return list(ctx.weg0), tuple(kanten), (None if unendlich_falls_getrennt(laenge) == INF else list(weg))


# ----------------------------------------------------------------------------------------------------------------------------- Messreihen

@dataclass(frozen=True)
class Raster:
    zellen: tuple
    block: str
    n: int            # Instanzen je Zelle
    text: str         # Beschreibung der Stichprobe (Familien, Instanzen)
    entfernung: bool


def raster(familie, variante, block=None):
    """Die eingefrorene Stichprobe zu Familie (None: alle Familien des Blocks zusammen) und Variante.

    Hauptreihe (haupt): Gitter, Hub-Netz, Zufallsnetz mit Verzögerung, 300 Instanzen je Zelle; sonst die Entfernungs-Reihe (entfernung):
    Gitter innen, Zufallsnetz, Hub-Netz, 100 Instanzen je Zelle, dieselben Instanzen unter allen drei Varianten."""
    if block is None:
        block = "haupt" if variante in ("mild", "stark") and (familie is None or familie in C.HAUPT_FAMILIEN) else "entfernung"
    d = W.lade(block)["zellen"]
    alle, n = (C.HAUPT_FAMILIEN, 300) if block == "haupt" else (C.ENTF_FAMILIEN, 100)
    fams = alle if familie is None else (familie,)
    zellen = tuple(d[f"{f}|{variante}"] for f in fams)
    namen = " + ".join(N.FAMILIEN_KURZ[f] for f in fams)
    return Raster(zellen, block, n, f"{namen}, {len(zellen) * n} Instanzen ({n} je Familie)", variante == "entfernung")


def endliche_instanzen(zellen, k):
    """Die Instanzen der Entfernungs-Zellen mit k kleiner als der Kantenzusammenhang λ (nur dort ist das Optimum endlich), als Indexlisten je Zelle."""
    return [W.mit_nur(z, lambda i, z=z: k < z["lam"][i]) for z in zellen]


def treppe_zeilen(r: Raster, k, t=0, nur=None):
    """Je Regel: Anteil (Σ Zuwachs der Regel durch Σ Zuwachs des Optimums), Treffer, Läufe zur Auswahl (Median, kleinster, größter Wert über alle Instanzen der Stichprobe).

    Bei Entfernung zählen nur Instanzen mit k < λ, falls `nur` nicht gegeben ist.
    Rückgabe (Zeilen, Zahl der Instanzen im Nenner, mittlerer Zuwachs des Optimums je Instanz, Läufe der Verzweigung)."""
    if nur is None and r.entfernung:
        nur = endliche_instanzen(r.zellen, k)
    n = sum(len(x) for x in nur) if nur is not None else sum(len(z["L0"]) for z in r.zellen)
    zeilen = []
    for regel in regeln_in_reihenfolge(r.entfernung):
        a = W.anteil(r.zellen, k, regel, t, nur)
        if regel == "d":
            hit, lauf = None, None
        else:
            hit = W.treffer(r.zellen, k, regel, t, nur)[0]
            lauf = None if regel == "c" else W.laeufe(r.zellen, k, regel)
        zeilen.append({"regel": regel, "name": REGEL_KURZ[regel], "anteil": a, "treffer": hit, "n": n, "laeufe": lauf})
    zo = W._summen(r.zellen, k, "b2", 0, nur)[1]
    return zeilen, n, (zo / n if n else float("nan")), W.laeufe(r.zellen, k, "opt")


def reihenfolge_text(anteile: dict):
    """Die Regeln aufsteigend nach Anteil; Regeln mit gleichem, auf drei Stellen gerundetem Anteil stehen mit „=“ zusammen."""
    gruppen = {}
    for regel, a in anteile.items():
        gruppen.setdefault(round(a, 3), []).append(regel)
    return " < ".join(f"{' = '.join(REGEL_KURZ[x] for x in gruppen[wert])} {zahl(wert)}" for wert in sorted(gruppen))


def anteile_je_k(r: Raster, ks=(1, 2, 3, 4), regeln=TREPPE, t=0):
    """{k: {Regel: Anteil}} über die Stichprobe (Experiment 2)."""
    return {k: {x: W.anteil(r.zellen, k, x, t) for x in regeln} for k in ks}


def hub_gegenfall(k, staerke):
    """Hub-Netz: (Instanzen, in denen der kürzeste Weg höchstens k Kanten hat, davon mit gleicher Länge nach größter Verzögerung und Wegteilmenge)."""
    z = W.lade("haupt")["zellen"][f"hub|{staerke}"]
    klein = [i for i in range(len(z["L0"])) if z["wl"][i] <= k]
    b1, b2 = W.spalte(z, k, "b1"), W.spalte(z, k, "b2")
    return len(klein), len(z["L0"]), sum(1 for i in klein if b1[i] == b2[i])


def gleichstand_reihe():
    """Experiment 6, Messreihe: für jede Zelle aus Stärke (mild, stark) und k = 2 bis 4 (drei Familien zusammen), ob die Rangfolge der Treppe unter jedem der sechs
    Gleichstands-Seeds streng gilt; dazu die größte Spannweite des Anteils über die Seeds. Rückgabe (Zahl der Zellen mit Rangfolge unter allen Seeds, Zahl der Zellen, größte Spannweite)."""
    gut = zellen = 0
    spann = 0.0
    for staerke in ("mild", "stark"):
        r = raster(None, staerke)
        for k in (2, 3, 4):
            zellen += 1
            gut += int(all(W.rangfolge_streng(r.zellen, k, t) for t in range(6)))
            for regel in TREPPE:
                lo, hi = W.spannweite_t(r.zellen, k, regel, range(6))
                spann = max(spann, hi - lo)
    return gut, zellen, spann


# ----------------------------------------------------------------------------------------------------------------------------- Verdikte

def verdict_instanz(a: Analyse):
    """Kernfrage auf dieser Instanz: wie viel des besten Zuwachses findet die Regel? Zähler und Nenner stehen im Text."""
    s = a.settings
    kopf = f"Auf dieser Instanz ({N.FAMILIEN_KURZ[s.familie]}, {C.VARIANTEN_KURZ[s.variante]}, k = {s.k}, Zufalls-Seed {s.seed}): "
    zeilen = [z for z in a.zeilen if z.regel in ("c", "b1", "v", "b2", "g")]
    if a.opt == INF:
        trennen = [z.name for z in zeilen if z.laenge == INF]
        if trennen:
            return "warning", kopf + f"Das Netz lässt sich mit {s.k} Kanten trennen (Kantenzusammenhang λ = {a.lam}). Es trennen: {', '.join(trennen)}. Die übrigen Regeln lassen einen Weg übrig."
        return "warning", kopf + f"Das Netz lässt sich mit {s.k} Kanten trennen (Kantenzusammenhang λ = {a.lam}), aber keine der Regeln trennt es."
    dopt = a.opt - a.L0
    if dopt == 0:
        return "info", kopf + f"Keine Störung von höchstens {s.k} Kanten verlängert den Weg (Länge {zahl(a.L0, 0)} bleibt). Es gibt keinen Anteil, den eine Regel verfehlen könnte."
    teile = []
    for regel in ("g", "b2", "v", "c") + (() if s.variante == "entfernung" else ("b1",)):
        z = zeile_von(a, regel)
        teile.append(f"{z.name} {zahl(z.zuwachs, 0)} ÷ {zahl(dopt, 0)} = {zahl(z.anteil)}")
    b2 = zeile_von(a, "b2")
    art = "success" if b2.laenge == a.opt else ("warning" if b2.anteil < 0.5 else "info")
    return art, (kopf + f"Das Optimum verlängert den Weg von {zahl(a.L0, 0)} auf {zahl(a.opt, 0)} (Zuwachs {zahl(dopt, 0)}). "
                 "Anteil = Zuwachs der Regel ÷ Zuwachs des Optimums: " + "; ".join(teile) + ".")


def verdict_treppe(r: Raster, k, zeilen, n, mittel):
    """Experiment 1: die Treppe der Regeln an der gewählten Stichprobe; die Reihenfolge wird aus den Zahlen gebildet."""
    if n == 0:
        return "info", (f"In dieser Stichprobe ({r.text}) gibt es für k = {k} keine Instanz, deren Optimum endlich ist (k ist mindestens so groß wie der Kantenzusammenhang λ): "
                        "Hier zählt, wer das Netz trennt, siehe Experiment 5.")
    a = {z["regel"]: z["anteil"] for z in zeilen if z["regel"] in TREPPE}
    d = next(z["anteil"] for z in zeilen if z["regel"] == "d")
    text = (f"In dieser Stichprobe ({r.text}; Nenner: {ganz(n)} Instanzen, Zuwachs des Optimums im Mittel {zahl(mittel, 1)}) erreichen die Regeln bei k = {k} diesen Anteil "
            f"des Zuwachses: {reihenfolge_text(a)}; Zufall {zahl(d)}.")
    if k == 1:
        hit = {z["regel"]: z["treffer"] for z in zeilen if z["regel"] in ("v", "b2", "g")}
        if all(h == n for h in hit.values()):
            return "success", text + f" Einzelwirkung, Wegteilmenge und gierig treffen das Optimum in allen {ganz(n)} Instanzen: Eine einzelne Störung wirkt nur auf dem kürzesten Weg, mit k = 1 kosten diese drei Regeln nichts."
        return "info", text + " Treffer des Optimums: " + ", ".join(f"{REGEL_KURZ[x]} {ganz(h)} von {ganz(n)}" for x, h in hit.items()) + "."
    g, b2 = a["g"], a["b2"]
    g0 = next(z["anteil"] for z in zeilen if z["regel"] == "g0")
    zusatz = (f" Die Kontrollregel „gierig (Anfangsweg)“, gierig mit Kandidaten nur auf dem Anfangsweg, liegt bei {zahl(g0)}, "
              f"{zahl(abs(g0 - b2), 3)} {'unter' if g0 < b2 else 'über'} der Wegteilmenge und {zahl(abs(g - g0), 3)} unter gierig.")
    return ("warning" if g - b2 > 0.05 else "info"), text + zusatz


def verdict_k(anteile, staerke, treffer1, n):
    """Experiment 2: k wächst. anteile = {k: {Regel: Anteil}} (k = 1 bis 4); treffer1 = {Regel: Treffer bei k = 1} bei n Instanzen."""
    a1, a4 = anteile[1], anteile[4]
    t1 = ", ".join(f"{REGEL_KURZ[x]} {ganz(h)} von {ganz(n)}" for x, h in treffer1.items())
    return "info", (f"Verzögerung {staerke}, drei Familien zusammen. Bei k = 1 treffen das Optimum: {t1}. "
                    f"Bei k = 4 liegt gierig bei {zahl(a4['g'])}, die Wegteilmenge bei {zahl(a4['b2'])}, die größte Verzögerung bei {zahl(a4['b1'])} und die Betweenness bei {zahl(a4['c'])} "
                    f"(Anteil des Zuwachses des Optimums; bei k = 1 sind es {zahl(a1['b1'])} und {zahl(a1['c'])}).")


def verdict_hub(k, staerke, n_klein, n, gleich):
    """Gegenfall zu Experiment 2: im Hub-Netz fällt die Wegteilmenge mit der größten Verzögerung zusammen, sobald der kürzeste Weg höchstens k Kanten hat."""
    return "info", (f"Gegenfall Hub-Netz (Verzögerung {staerke}, k = {k}): In {ganz(n_klein)} von {ganz(n)} Instanzen hat der kürzeste Weg höchstens {k} Kanten; in {ganz(gleich)} von {ganz(n_klein)} dieser Instanzen "
                    "haben die größte Verzögerung und die Wegteilmenge dieselbe Weglänge. Hat der Weg höchstens k Kanten, gibt es für die Wegteilmenge nur eine Wahl, alle Wegkanten; die größte Verzögerung trifft dieselben Kanten.")


def verdict_zweiwege(p, zeilen):
    """Experiment 3: Anteil der Wegteilmenge je k bei p gleich langen Wegen (aus den Zeilen gezählt)."""
    unter = [z for z in zeilen if z["opt"] == z["L0"]]
    ab = [z for z in zeilen if z["opt"] > z["L0"]]
    teile = ", ".join(f"k = {z['k']}: {zahl(z['b2'] - z['L0'], 0)} ÷ {zahl(z['opt'] - z['L0'], 0)}" for z in ab)
    text = f"{p} gleich lange Wege mit je zwei Kanten. Anteil der Wegteilmenge (Zuwachs ÷ Zuwachs des Optimums): {teile}."
    if unter:
        ks = ", ".join(str(z["k"]) for z in unter)
        text += f" Bei k = {ks} bleibt auch das Optimum bei {zahl(unter[0]['L0'], 0)}: Zuwachs 0, es gibt keinen Anteil, und keine Regel kostet etwas."
    return "info", text


def verdict_falle(z, z1):
    """Experiment 4: derselbe Anteil, ein anderes Weglängen-Verhältnis. z: Zeile des gewählten Vorlaufs, z1: Zeile ohne Vorlauf."""
    if z["vorlauf"] == 0:
        return "info", (f"Ohne Vorlauf liegt die Regel größte Verzögerung bei Länge {z['b1']} gegen {z['opt']} im Optimum (ohne Störung {z['L0']}): Anteil {zahl(z['anteil'], 3)}, "
                        f"Weglängen-Verhältnis {zahl(z['verhaeltnis'], 3)}. Schieben Sie den Vorlauf nach rechts: Der Anteil bleibt, das Verhältnis wandert.")
    return "warning", (f"Mit Vorlauf {z['vorlauf']} vor dem Start liegt die Regel größte Verzögerung bei Länge {z['b1']} gegen {z['opt']} im Optimum (ohne Störung {z['L0']}). "
                       f"Anteil des Zuwachses: ({z['b1']} − {z['L0']}) ÷ ({z['opt']} − {z['L0']}) = {zahl(z['anteil'], 3)} (ohne Vorlauf {zahl(z1['anteil'], 3)}); "
                       f"Weglängen-Verhältnis {z['b1']} ÷ {z['opt']} = {zahl(z['verhaeltnis'], 3)} (ohne Vorlauf {zahl(z1['verhaeltnis'], 3)}). "
                       "Die Regel ist nicht besser geworden, nur das Maß.")


def verdict_entfernung(zeilen_ent, zeilen_stark, k, n):
    """Experiment 5, Fall k < λ: Entfernung gegen starke Verzögerung auf denselben Instanzen (Anteil je Regel); der größte Abstand steht im Text."""
    ent = {z["regel"]: z["anteil"] for z in zeilen_ent if z["regel"] in ("c", "v", "b2", "g")}
    sta = {z["regel"]: z["anteil"] for z in zeilen_stark if z["regel"] in ("c", "v", "b2", "g")}
    abstand = max(abs(ent[r] - sta[r]) for r in ent)
    teile = ", ".join(f"{REGEL_KURZ[r]} {zahl(ent[r])} gegen {zahl(sta[r])}" for r in ("g", "b2", "v", "c"))
    return "info", (f"Für k = {k} unterhalb des Kantenzusammenhangs λ ({ganz(n)} Instanzen aus drei Familien): Anteil bei Entfernung gegen Anteil bei starker Verzögerung auf denselben Instanzen: {teile}. "
                    f"Der größte Abstand beträgt {zahl(abstand, 3)}.")


def trennen_zaehler(zellen, lam, k):
    """({Regel: Zahl der Instanzen, in denen die Regel trennt}, Zahl der Instanzen mit Kantenzusammenhang λ) für k = λ, über die Zellen."""
    idx = [W.mit_nur(z, lambda i, z=z: z["lam"][i] == lam) for z in zellen]
    n = sum(len(x) for x in idx)
    return {r: sum(W.trennt(z, k, r, 0, x)[0] for z, x in zip(zellen, idx)) for r in ("g", "b2", "v", "c")}, n


def verdict_trennen(lam, zaehler, n):
    """Experiment 5, Fall k = λ: Zahl der Instanzen, in denen die Regel das Netz trennt."""
    if n == 0:
        return "info", f"In dieser Stichprobe gibt es keine Instanz mit Kantenzusammenhang λ = {lam}."
    teile = ", ".join(f"{REGEL_KURZ[r]} {ganz(zaehler[r])} von {ganz(n)}" for r in ("g", "b2", "v", "c"))
    zusatz = ""
    if lam == 2:
        zusatz = " Bei λ = 2 und k = 2 können Einzelwirkung und Wegteilmenge nie trennen: Ein Weg kreuzt einen Schnitt aus zwei Kanten genau einmal, also liegt höchstens eine Schnittkante auf ihm."
    return "info", f"Trennen mit k = λ = {lam} (Instanzen mit diesem λ: {ganz(n)}): {teile}.{zusatz}"


def verdict_gleichstand(laengen_je_t, gut, zellen, spann):
    """Experiment 6: auf dieser Instanz schwankt die Weglänge je Regel über die sechs Gleichstands-Seeds; laengen_je_t = {Regel: [Länge je Seed]}."""
    schwankende = [REGEL_KURZ[r] for r, ls in laengen_je_t.items() if len(set(ls)) > 1]
    if schwankende:
        t1 = f"Auf dieser Instanz schwankt die Weglänge über die sechs Gleichstands-Seeds bei: {', '.join(schwankende)}."
    else:
        t1 = "Auf dieser Instanz bleibt die Weglänge jeder Regel über alle sechs Gleichstands-Seeds gleich."
    return "info", (t1 + f" In der Messreihe (3 Familien, Stärke mild oder stark, k = 2 bis 4) gilt die Rangfolge der Treppe in {gut} von {zellen} Zellen unter allen sechs Gleichstands-Seeds; "
                    f"der Anteil einer Regel schwankt dort über die Seeds um höchstens {zahl(spann, 3)}.")


# ----------------------------------------------------------------------------------------------------------------------------- weitere Tabellen und Verdikte

def familien_tabelle(staerke, k, t=0):
    """Je Familie (Hauptreihe): Anteil der Regeln der Treppe, Treffer von gierig, Läufe der Verzweigung (Median) bei k; dazu die Gepoolte Zeile 'alle'."""
    zeilen = []
    for f in (*C.HAUPT_FAMILIEN, None):
        r = raster(f, staerke)
        z, n, mittel, opt_l = treppe_zeilen(r, k, t)
        a = {x["regel"]: x["anteil"] for x in z}
        g = next(x["treffer"] for x in z if x["regel"] == "g")
        zeilen.append({"familie": "alle drei Familien" if f is None else N.FAMILIEN_KURZ[f], "n": n, "mittel": mittel, "anteile": a, "g_treffer": g, "opt_median": opt_l[0], "opt_max": opt_l[2]})
    return zeilen


def verhaeltnis_zeilen(k, staerke="mild"):
    """Experiment 4, Messreihe: je Regel der Anteil des Zuwachses und das Weglängen-Verhältnis (Σ Länge Regel ÷ Σ Länge Optimum), drei Familien zusammen."""
    r = raster(None, staerke)
    return [{"regel": x, "name": REGEL_KURZ[x], "anteil": W.anteil(r.zellen, k, x), "verhaeltnis": W.laengen_verhaeltnis(r.zellen, k, x)} for x in TREPPE]


def verdict_verhaeltnis(k, staerke, zeilen):
    z = {x["regel"]: x for x in zeilen}
    b1, c = z["b1"], z["c"]
    return "info", (f"Verzögerung {staerke}, drei Familien, k = {k}: größte Verzögerung hat den Anteil {zahl(b1['anteil'])} und das Weglängen-Verhältnis {zahl(b1['verhaeltnis'])}, "
                    f"Betweenness den Anteil {zahl(c['anteil'])} und das Verhältnis {zahl(c['verhaeltnis'])}. Das Verhältnis liegt bei beiden Regeln höher als der Anteil, weil die Länge ohne Störung in Zähler und Nenner steckt.")


def gleichstand_tabelle(k):
    """Experiment 6, Messreihe je Familie (Hauptreihe, mild): Instanzen mit mehr als einem kürzesten Weg, Gleichstand der Betweenness an der Auswahlgrenze, gierig schwankt über die sechs Seeds."""
    zeilen = []
    for f in C.HAUPT_FAMILIEN:
        z = raster(f, "mild").zellen
        mw, n = W.mehrere_wege(z)
        gr, _ = W.auswahlgrenze(z, k, "c")
        sw, _ = W.schwankt(z, k, "g", range(6))
        zeilen.append({"familie": N.FAMILIEN_KURZ[f], "n": n, "mehrere": mw, "grenze_c": gr, "g_schwankt": sw})
    return zeilen


SKALA_CMAX = (3, 10, 100)


def skala_zeilen(staerke, k):
    """Experiment 6, Kostenspannweite (Gitter und Zufallsnetz zusammen, je 100 Instanzen): Anteile der Treppe und Instanzen mit mehr als einem kürzesten Weg je cmax."""
    d = W.lade("skala")["zellen"]
    zeilen = []
    for cmax in SKALA_CMAX:
        zellen = tuple(d[f"{cmax}|{f}|{staerke}"] for f in ("gitter", "zufall"))
        mw, n = W.mehrere_wege(zellen)
        zeilen.append({"cmax": cmax, "anteile": {x: W.anteil(zellen, k, x) for x in TREPPE}, "mehrere": mw, "n": n, "streng": W.rangfolge_streng(zellen, k)})
    return zeilen


def skala_pruefung():
    """(Zeilen, in denen die Rangfolge der Treppe streng gilt, Zeilen, größte Veränderung des Anteils einer Regel über die drei Kostenspannweiten)."""
    streng = gesamt = 0
    spann = 0.0
    for staerke in ("mild", "stark"):
        for k in (2, 3, 4):
            zs = skala_zeilen(staerke, k)
            streng += sum(1 for z in zs if z["streng"])
            gesamt += len(zs)
            for x in TREPPE:
                werte = [z["anteile"][x] for z in zs]
                spann = max(spann, max(werte) - min(werte))
    return streng, gesamt, spann


def verdict_skala(streng, gesamt, spann):
    return "info", (f"Bei Fahrzeiten bis 3, bis 10 und bis 100 (Gitter und Zufallsnetz, mild und stark, k = 2 bis 4) gilt die Rangfolge der Treppe in {streng} von {gesamt} Zeilen; "
                    f"der Anteil einer Regel ändert sich über die drei Spannweiten um höchstens {zahl(spann, 3)}. Je kleiner die Spannweite, desto mehr Instanzen haben mehrere gleich kurze Wege.")
