"""Neu rechnen als Band: Die ersten Instanzen jeder Zelle der eingefrorenen Messreihen werden mit dem Erzeuger (tools/nvt_make_tables.py) neu berechnet und
mit daten/*.json verglichen. Ganze Zahlen exakt; Zeiten kommen in den Daten nicht vor. Der volle Abgleich: `python tools/nvt_make_tables.py --check --alle`."""

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import nvt_make_tables as T  # noqa: E402

N_BAND = 4


@pytest.mark.parametrize("block", T.BLOECKE)
def test_die_ersten_instanzen_jeder_zelle_rechnen_sich_gleich_nach(block):
    soll = json.loads((T.DATEN / f"{block}.json").read_text(encoding="utf-8"))
    fehler = []
    for schluessel, z in soll["zellen"].items():
        ts = tuple(range(len(next(iter(z["k"]["1"]["L"].values())))))
        teil = z["seeds"][:N_BAND]
        if block == "skala":
            cmax, fam, var = schluessel.split("|")
            ist = T.aufzeichnen(fam, var, teil, int(cmax), ts)
        else:
            fam, var = schluessel.split("|")
            ist = T.aufzeichnen(fam, var, teil, 10, ts)
        T._vergleiche({k: v for k, v in z.items() if k != "seeds"}, {k: v for k, v in ist.items() if k != "seeds"}, schluessel, fehler, N_BAND)
    assert not fehler, fehler[:5]


def test_die_seeds_folgen_dem_schema_der_entscheidungsregeln():
    haupt = json.loads((T.DATEN / "haupt.json").read_text(encoding="utf-8"))["zellen"]
    for fi, f in enumerate(T.FAM_HAUPT):
        for si, st in enumerate(T.STAERKEN):
            assert haupt[f"{f}|{st}"]["seeds"] == [8_100_000 + 100_000 * si + 10_000 * fi + i for i in range(300)]
    entf = json.loads((T.DATEN / "entfernung.json").read_text(encoding="utf-8"))["zellen"]
    for fi, f in enumerate(T.FAM_ENTF):
        assert entf[f"{f}|entfernung"]["seeds"] == [8_300_000 + 10_000 * fi + i for i in range(100)]
        assert entf[f"{f}|entfernung"]["seeds"] == entf[f"{f}|stark"]["seeds"]


def test_der_kopf_des_erzeugers_nennt_die_entscheidungsregeln_k1_bis_k10():
    kopf = T.__doc__
    for i in range(1, 11):
        assert f"K{i} " in kopf or f"K{i}\n" in kopf
