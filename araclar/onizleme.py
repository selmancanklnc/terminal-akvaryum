"""Draw frame packs as images, the way a terminal would: README previews and visual checks.

    python araclar/onizleme.py kare  palyaco-baligi 3.0 cikti.png
    python araclar/onizleme.py video palyaco-baligi docs/palyaco-baligi.webp --sure 4 --genislik 360
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from terminal_akvaryum import paket  # noqa: E402

FONTS = ("/System/Library/Fonts/Menlo.ttc", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
         "C:/Windows/Fonts/consola.ttf")


def _font(size: int):
    from PIL import ImageFont

    for path in FONTS:
        if Path(path).is_file():
            return ImageFont.truetype(path, size)
    raise SystemExit("no monospace font found (Menlo, DejaVu Sans Mono or Consolas)")


def ciz(sahne: paket.Sahne, index: int, font):
    from PIL import Image, ImageDraw

    left, top, right, bottom = font.getbbox("M")
    cw = round(font.getlength("M"))
    ch = round(font.size * 1.2)
    glyphs, ink, paper = sahne.katmanlar(index)
    image = Image.new("RGB", (sahne.sutun * cw, sahne.satir * ch))
    draw = ImageDraw.Draw(image)
    for y in range(sahne.satir):
        for x in range(sahne.sutun):
            c = y * sahne.sutun + x
            bg = tuple(paper[3 * c:3 * c + 3])
            if bg != (0, 0, 0):
                draw.rectangle((x * cw, y * ch, (x + 1) * cw - 1, (y + 1) * ch - 1), fill=bg)
            if glyphs[c] != 32:
                draw.text((x * cw, y * ch), chr(glyphs[c]), font=font, fill=tuple(ink[3 * c:3 * c + 3]))
    return image


def _kapla(image, width: int, height: int):
    """Scale to cover width x height, then centre-crop: every preview gets the same frame."""
    scale = max(width / image.width, height / image.height)
    resized = image.resize((round(image.width * scale), round(image.height * scale)), resample=3)  # bicubic
    left, top = (resized.width - width) // 2, (resized.height - height) // 2
    return resized.crop((left, top, left + width, top + height))


def _sahne(kimlik: str) -> paket.Sahne:
    return paket.oku((ROOT / "src/terminal_akvaryum/veri" / f"{kimlik}.akv").read_bytes())


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    modes = parser.add_subparsers(dest="mod", required=True)
    kare = modes.add_parser("kare")
    kare.add_argument("kimlik")
    kare.add_argument("saniye", type=float)
    kare.add_argument("cikti", type=Path)
    video = modes.add_parser("video")
    video.add_argument("kimlik")
    video.add_argument("cikti", type=Path)
    video.add_argument("--baslangic", type=float, default=0.0)
    video.add_argument("--sure", type=float, default=4.0)
    video.add_argument("--fps", type=int, default=12)
    video.add_argument("--genislik", type=int, default=360)
    video.add_argument("--yukseklik", type=int, default=480,
                       help="crop every preview to the same size so README rows line up")
    args = parser.parse_args()

    sahne = _sahne(args.kimlik)
    font = _font(14)
    if args.mod == "kare":
        ciz(sahne, int(args.saniye * sahne.fps) % len(sahne.kareler), font).save(args.cikti)
        return
    frames = []
    for n in range(round(args.sure * args.fps)):
        index = int((args.baslangic + n / args.fps) * sahne.fps) % len(sahne.kareler)
        image = ciz(sahne, index, font)
        frames.append(_kapla(image, args.genislik, args.yukseklik))
    args.cikti.parent.mkdir(parents=True, exist_ok=True)
    frames[0].save(args.cikti, save_all=True, append_images=frames[1:], duration=round(1000 / args.fps),
                   loop=0, quality=72, method=6)
    print(f"{args.cikti}: {args.cikti.stat().st_size / 1e3:.0f} KB")


if __name__ == "__main__":
    main()
