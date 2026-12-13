"""Die kopierten gemeinsamen Module gegen gespeicherte Hashes: nvt_rng.py (Vorlage rng_splitmix64_exact.py) und modul_frisch.py sind unveränderte Kopien.

Ändert jemand die Kopie, schlägt der Test an; die Vorlage selbst prüft das Website-Repo (tests/test_rng_template.py). Wer die Vorlage bewusst erneuert, kopiert
neu und schreibt den neuen Hash hier hinein."""

import hashlib
from pathlib import Path

from nvt_rng import SplitMix64

ROOT = Path(__file__).resolve().parent.parent
HASH_RNG = "d69b2b2fd67c1234cc0d79249676a662a2189d02803eea7d2edfb04b7a505a3f"          # tools/templates/rng_splitmix64_exact.py, Stand 2026-12-13
HASH_MODUL_FRISCH = "68af7784ee3c1774c48837c5764a4981691c04bd89dad833c2528fae61f68b2f"   # modul_frisch.py aus dem Portfolio, Stand 2026-12-13


def _sha(name):
    return hashlib.sha256((ROOT / name).read_bytes()).hexdigest()


def test_rng_ist_die_unveraenderte_kopie_der_vorlage():
    assert _sha("nvt_rng.py") == HASH_RNG


def test_modul_frisch_ist_die_unveraenderte_kopie():
    assert _sha("modul_frisch.py") == HASH_MODUL_FRISCH


def test_splitmix64_bekannte_werte():
    """Bekannter Wert der Referenzumsetzung: Zufalls-Seed 0 beginnt mit 0xE220A8397B1DCDAF."""
    assert SplitMix64(0).next_u64() == 0xE220A8397B1DCDAF
    r1, r2 = SplitMix64(12345), SplitMix64(12345)
    assert [r1.next_u64() for _ in range(5)] == [r2.next_u64() for _ in range(5)]
    assert all(0 <= SplitMix64(s).below(7) < 7 for s in range(50))


def test_kein_python_hash_als_zufalls_seed_im_code():
    """`hash()` ist je Prozess verschieden (Zeichenketten): nirgends im Code eine Zufalls-Seed daraus bilden."""
    import re
    for pfad in list(ROOT.glob("nvt_*.py")) + list((ROOT / "tools").glob("*.py")):
        assert not re.search(r"(?<![\w.])hash\(", pfad.read_text(encoding="utf-8")), pfad.name
