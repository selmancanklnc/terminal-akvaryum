"""Frame pack format (.akv): pre-rendered ASCII scenes, readable with the standard library only.

Layout:
    b"AKV1" | uint32 header length (big endian) | UTF-8 JSON header | xz stream of frames

Each frame in the xz stream is, row-major:
    rows*cols   bytes  glyphs (ASCII 32-126; 32 draws background only)
    rows*cols*3 bytes  ink RGB
    rows*cols*3 bytes  paper RGB (background)
"""

from __future__ import annotations

import json
import lzma
import struct
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path
from typing import BinaryIO

MAGIC = b"AKV1"
_LENGTH = struct.Struct(">I")


@dataclass(frozen=True)
class Sahne:
    """A decoded scene: header fields plus every frame's raw bytes."""

    kimlik: str
    fps: int
    satir: int
    sutun: int
    kareler: tuple[bytes, ...]

    @property
    def hucre(self) -> int:
        return self.satir * self.sutun

    @property
    def sure(self) -> float:
        return len(self.kareler) / self.fps

    def katmanlar(self, index: int) -> tuple[bytes, bytes, bytes]:
        """Return (glyphs, ink, paper) of one frame as memory-cheap byte slices."""
        frame = self.kareler[index]
        cells = self.hucre
        return frame[:cells], frame[cells:cells * 4], frame[cells * 4:]


def yaz(path: Path, kimlik: str, fps: int, satir: int, sutun: int, kareler: Iterable[bytes]) -> int:
    """Write a pack; return the number of frames written."""
    frame_size = satir * sutun * 7
    header = json.dumps({"kimlik": kimlik, "fps": fps, "satir": satir, "sutun": sutun,
                         "kare_boyutu": frame_size}, ensure_ascii=False).encode()
    count = 0
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    with tmp.open("wb") as out:
        out.write(MAGIC + _LENGTH.pack(len(header)) + header)
        compressor = lzma.LZMACompressor(preset=9 | lzma.PRESET_EXTREME)
        for frame in kareler:
            if len(frame) != frame_size:
                raise ValueError(f"frame {count} has {len(frame)} bytes, expected {frame_size}")
            out.write(compressor.compress(frame))
            count += 1
        out.write(compressor.flush())
    # Patch the real frame count in only after every frame is known.
    _rewrite_header(tmp, count)
    tmp.replace(path)
    return count


def _rewrite_header(path: Path, count: int) -> None:
    with path.open("rb") as f:
        data = f.read()
    header, offset = _read_header(data)
    header["kare_sayisi"] = count
    encoded = json.dumps(header, ensure_ascii=False).encode()
    with path.open("wb") as f:
        f.write(MAGIC + _LENGTH.pack(len(encoded)) + encoded + data[offset:])


def _read_header(data: bytes) -> tuple[dict, int]:
    if data[:4] != MAGIC:
        raise ValueError("not a terminal-akvaryum frame pack")
    (length,) = _LENGTH.unpack_from(data, 4)
    start = 4 + _LENGTH.size
    return json.loads(data[start:start + length]), start + length


def baslik(source: BinaryIO | Path) -> dict:
    """Read only the JSON header (cheap: used by the scene list)."""
    if isinstance(source, Path):
        with source.open("rb") as f:
            return baslik(f)
    head = source.read(8)
    if head[:4] != MAGIC:
        raise ValueError("not a terminal-akvaryum frame pack")
    (length,) = _LENGTH.unpack_from(head, 4)
    return json.loads(source.read(length))


def oku(data: bytes) -> Sahne:
    header, offset = _read_header(data)
    raw = lzma.decompress(data[offset:])
    size = header["kare_boyutu"]
    if len(raw) != size * header["kare_sayisi"]:
        raise ValueError("frame pack is truncated")
    frames = tuple(raw[i:i + size] for i in range(0, len(raw), size))
    return Sahne(header["kimlik"], header["fps"], header["satir"], header["sutun"], frames)
