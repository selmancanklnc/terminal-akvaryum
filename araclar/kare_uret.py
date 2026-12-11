"""Render ASCII Lab scenes once, at full quality, into terminal-akvaryum frame packs.

Players never run this: they only read the packs. It needs the upstream checkout
(https://github.com/sapozhkov/ascii-lab-public, MIT) plus numpy, Pillow, opencv-python-headless
and a C/C++ compiler (cc) for the lotus and bird scenes.

    python araclar/kare_uret.py --kaynak /path/to/ascii-lab-public --hedef src/terminal_akvaryum/veri [kimlik ...]
"""

from __future__ import annotations

import argparse
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from terminal_akvaryum import paket  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kararlilastir import kararlilastir  # noqa: E402

UPSTREAM_COMMIT = "d6e51e28144702ba7134d1c520c45d2c5b6d1557"


def _frame(np, chars, ink, paper, *, glyph_offset: int, color_scale: float):
    """Normalise one scene's layers to ASCII bytes + uint8 RGB ink and paper."""
    chars = np.asarray(chars).astype(np.int16) + glyph_offset
    chars = np.where((chars < 32) | (chars > 126), 32, chars).astype(np.uint8)
    ink = np.clip(np.asarray(ink, dtype=np.float32) * color_scale, 0, 255).round().astype(np.uint8)
    if paper is None:
        paper = np.zeros_like(ink)
    else:
        paper = np.broadcast_to(np.asarray(paper, dtype=np.float32), ink.shape)
        paper = np.clip(paper * color_scale, 0, 255).round().astype(np.uint8)
    return chars, ink, paper


def _pack(np, layers):
    chars, ink, paper = layers
    return np.ascontiguousarray(chars).tobytes() + np.ascontiguousarray(ink).tobytes() + \
        np.ascontiguousarray(paper).tobytes()


# Each producer runs inside the scene's folder and returns (fps, frame count, frame(i) -> layers).

def palyaco(np):
    import clownfish

    period, fps = clownfish.LOOP, clownfish.FPS
    return fps, round(period * fps), lambda i: _frame(
        np, *clownfish.grid(i / fps, clownfish.ROWS_CODE), None, glyph_offset=32, color_scale=255)


def denizanasi(np):
    import jellyfish

    scene, fps = jellyfish.Scene(), jellyfish.FPS
    return fps, round(jellyfish.SECONDS * fps), lambda i: _frame(
        np, *scene.grid(i / fps), None, glyph_offset=32, color_scale=255)


def kopekbaligi(np):
    sys.path.insert(0, os.getcwd())
    from proto.shark_studies import cutoff_render as shark

    frames, camera, swimmer_times, _ = shark.release_loop()
    fps = shark.FPS
    count = round(shark.LOOP_SECONDS * fps)

    def frame(i):
        chars, ink, paper = shark.grid(frames[i], camera, i / fps, swimmer_times[i])
        return _frame(np, chars, ink, paper, glyph_offset=32, color_scale=1)

    return fps, count, frame


def nilufer(np):
    from PIL import Image

    sys.path.insert(0, str(Path("runtime").resolve()))
    import lotus
    from ascii_preview import AsciiCamera
    from leaf_flow import LeafFlowGarden
    from living import SIZE

    garden = LeafFlowGarden()
    columns = 135  # the upstream player's widest grid
    rows = round(columns * 8 / 9)
    first = round(rows * garden.panel.crop_top / SIZE[1])
    last = round(rows * (garden.panel.crop_top + garden.panel.scene_height) / SIZE[1])
    camera = AsciiCamera(columns, rows)
    fps = 24  # upstream plays 12 to keep up in real time; offline we can afford the MP4 rate

    def frame(i):
        codes, rgb = camera.grid(Image.fromarray(garden.frame(i / fps)))
        ink = np.clip(rgb[first:last].astype(np.float32) * 1.15 + 14, 0, 255)
        return _frame(np, codes[first:last], ink, None, glyph_offset=0, color_scale=1)

    return fps, lotus.PERIOD * fps, frame


def kus(np):
    import shutil
    import tempfile

    import cv2
    import flight as motion
    import forest
    import render

    cv2.setNumThreads(1)
    render.FONT = render.find_font(None)
    trees, camera, frames = render.scene()
    closed, opened = forest.light_forest(trees, camera)
    upper = forest.upper_trees(frames[11 * motion.FPS][1])
    work = Path(tempfile.mkdtemp(prefix="akvaryum-kus-"))
    library = render.compile_tracer(work)
    intact = render.Tracer(library, np.concatenate((closed, upper)), wing_shadow=True).__enter__()
    tracer = render.Tracer(library, np.concatenate((opened, upper)), wing_shadow=True).__enter__()
    renderer = render.Renderer(intact, tracer, frames)
    view = renderer.view

    def frame(i):
        pose, cam = frames[i]
        bird, _, _ = motion.wings(pose)
        # Upstream's live player traces (1, 14) on every other frame to keep up; use the MP4 quality.
        field = renderer.trace(cam, bird, 2, 38)
        paper, ink, codes, coverage, _ = view.cell_colors(field)
        visible = coverage > .24
        paper[visible] *= .24
        ink[visible] *= .22
        return _frame(np, codes, ink, paper, glyph_offset=32, color_scale=1)

    frame.cleanup = lambda: shutil.rmtree(work, ignore_errors=True)
    return motion.FPS, len(frames), frame


def dort_mevsim(np):
    sys.path.insert(0, str(Path("runtime").resolve()))
    import four_seasons

    view = four_seasons.create_view()
    view.camera.terminal_cells = True
    fps = four_seasons.FPS

    def frame(i):
        glyphs, ink, paper = view.frame(i / fps)
        return _frame(np, glyphs, ink, paper, glyph_offset=0, color_scale=1)

    return fps, round(four_seasons.DURATION * fps), frame


def kilic_baligi(np):
    import marlin

    marlin.cv2.setNumThreads(1)
    exposures, events = marlin.encounter()
    printer = marlin.Printer()

    def frame(i):
        codes, ink, paper, _ = marlin.scene_cells(*exposures[i], events, printer)
        return _frame(np, codes, ink, paper, glyph_offset=32, color_scale=1)

    return marlin.FPS, len(exposures), frame


def bazalt(np):
    import bathyscaphe
    from basalt_scene.render import DURATION, FPS

    return FPS, FPS * DURATION, lambda i: _frame(
        np, *bathyscaphe.terminal_cells(i), glyph_offset=32, color_scale=255)


# kimlik: (upstream folder, producer)
SAHNELER = {
    "palyaco-baligi": ("01-clownfish", palyaco),
    "denizanasi": ("02-jellyfish-heart", denizanasi),
    "kopekbaligi": ("03-shark-intercept/source", kopekbaligi),
    "nilufer": ("04-lotus", nilufer),
    "kus": ("05-bird-canopy", kus),
    "dort-mevsim": ("06-four-seasons", dort_mevsim),
    "kilic-baligi": ("07-marlin", kilic_baligi),
    "bazalt-kemer": ("08-basalt-arch", bazalt),
}


def uret(kimlik: str, kaynak: Path, hedef: Path) -> None:
    import numpy as np

    folder, producer = SAHNELER[kimlik]
    os.chdir(kaynak / folder)
    sys.path.insert(0, os.getcwd())
    os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
    started = time.monotonic()
    fps, count, frame = producer(np)
    first = frame(0)
    rows, cols = first[0].shape
    print(f"[{kimlik}] {cols}x{rows} hücre, {count} kare, {fps} fps; hazırlık {time.monotonic() - started:.0f} sn",
          flush=True)

    def frames():
        yield _pack(np, first)
        for i in range(1, count):
            layers = frame(i)
            if layers[0].shape != (rows, cols):
                raise ValueError(f"{kimlik}: frame {i} is {layers[0].shape}, expected {(rows, cols)}")
            yield _pack(np, layers)
            if i % 48 == 0:
                print(f"[{kimlik}] {i}/{count} ({time.monotonic() - started:.0f} sn)", flush=True)

    try:
        written = paket.yaz(hedef / f"{kimlik}.akv", kimlik, fps, rows, cols, frames())
    finally:
        getattr(frame, "cleanup", lambda: None)()
    kararlilastir(hedef / f"{kimlik}.akv")
    size = (hedef / f"{kimlik}.akv").stat().st_size / 1e6
    print(f"[{kimlik}] bitti: {written} kare, {size:.1f} MB, {time.monotonic() - started:.0f} sn", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--kaynak", type=Path, required=True, help="ascii-lab-public checkout")
    parser.add_argument("--hedef", type=Path, default=ROOT / "src/terminal_akvaryum/veri")
    parser.add_argument("-j", "--paralel", type=int, default=1, help="scenes rendered at once")
    parser.add_argument("kimlik", nargs="*", help=f"scenes to render (default: all): {', '.join(SAHNELER)}")
    args = parser.parse_args()
    unknown = [k for k in args.kimlik if k not in SAHNELER]
    if unknown:
        parser.error(f"unknown scene: {', '.join(unknown)}")
    kaynak, hedef = args.kaynak.resolve(), args.hedef.resolve()
    selected = args.kimlik or list(SAHNELER)
    if len(selected) == 1:
        return uret(selected[0], kaynak, hedef)

    # Each scene changes directory and imports modules with clashing names: one process per scene.
    import subprocess
    from concurrent.futures import ThreadPoolExecutor

    def run(kimlik):
        command = [sys.executable, __file__, "--kaynak", str(kaynak), "--hedef", str(hedef), kimlik]
        return kimlik, subprocess.run(command).returncode

    with ThreadPoolExecutor(max_workers=max(1, args.paralel)) as pool:
        failed = [k for k, code in pool.map(run, selected) if code]
    if failed:
        raise SystemExit(f"failed: {', '.join(failed)}")


if __name__ == "__main__":
    main()
