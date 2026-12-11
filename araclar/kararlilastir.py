"""Hold colours that only flicker: fewer cells change per frame, so the terminal gets far less data.

A cell keeps the colour it last showed until the new colour differs by more than `tolerans`
on some channel (0-255), or its glyph changes. The change is invisible at a few levels but it
cuts redrawn cells sharply (e.g. 86% -> 22% per frame in the basalt scene). Idempotent.

    python araclar/kararlilastir.py src/terminal_akvaryum/veri/*.akv
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from terminal_akvaryum import paket  # noqa: E402

TOLERANS = 6


def kararli_kareler(sahne: paket.Sahne, tolerans: int = TOLERANS):
    import numpy as np

    cells = sahne.hucre
    shown = None
    for frame in sahne.kareler:
        data = np.frombuffer(frame, np.uint8)
        glyphs = data[:cells]
        ink = data[cells:4 * cells].reshape(cells, 3)
        paper = data[4 * cells:].reshape(cells, 3)
        if shown is None:
            shown = [glyphs.copy(), ink.copy(), paper.copy()]
        else:
            new_glyph = glyphs != shown[0]
            for layer, new in ((1, ink), (2, paper)):
                moved = np.abs(new.astype(np.int16) - shown[layer]).max(axis=1) > tolerans
                update = moved | new_glyph
                shown[layer][update] = new[update]
            shown[0] = glyphs.copy()
        yield shown[0].tobytes() + shown[1].tobytes() + shown[2].tobytes()


def kararlilastir(path: Path, tolerans: int = TOLERANS) -> tuple[float, float]:
    before = path.stat().st_size
    sahne = paket.oku(path.read_bytes())
    paket.yaz(path, sahne.kimlik, sahne.fps, sahne.satir, sahne.sutun, kararli_kareler(sahne, tolerans))
    return before / 1e6, path.stat().st_size / 1e6


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("paketler", nargs="+", type=Path)
    parser.add_argument("--tolerans", type=int, default=TOLERANS)
    args = parser.parse_args()
    for path in args.paketler:
        before, after = kararlilastir(path, args.tolerans)
        print(f"{path.name}: {before:.1f} MB -> {after:.1f} MB")


if __name__ == "__main__":
    main()
