"""Druckt die Tabellenzeilen und Sätze, die die README aus den eingefrorenen Messreihen übernimmt (dieselben, die tests/test_claims.py in der README sucht).

Aufruf: python tools/nvt_readme_zeilen.py [Name ...]; ohne Namen alle."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

import test_claims as T  # noqa: E402


def main(argv):
    namen = argv[1:] or [*T.ZEILEN, "saetze"]
    for name in namen:
        print(f"## {name}")
        if name == "saetze":
            for n, s in T.saetze():
                print(f"[{n}] {s}")
        else:
            print("\n".join(T.ZEILEN[name]()))
        print()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
