"""Cross-platform terminal plumbing: ANSI output, low priority, non-blocking keys, sizing."""

from __future__ import annotations

import os
import shutil
import sys
import time

WINDOWS = os.name == "nt"

# Key names returned by Klavye.oku()
SOL, SAG, BOSLUK, CIKIS = "sol", "sag", "bosluk", "cikis"


def hazirla() -> None:
    """Enable ANSI escape codes and UTF-8 output; on Windows this needs the console API."""
    if WINDOWS:
        import ctypes

        kernel32 = ctypes.windll.kernel32
        kernel32.SetConsoleOutputCP(65001)
        handle = kernel32.GetStdHandle(-11)  # STD_OUTPUT_HANDLE
        mode = ctypes.c_uint32()
        if kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
            # ENABLE_PROCESSED_OUTPUT | ENABLE_VIRTUAL_TERMINAL_PROCESSING
            kernel32.SetConsoleMode(handle, mode.value | 0x0001 | 0x0004)
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure:
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except (ValueError, OSError):
                pass


def onceligi_dusur() -> None:
    """Let real work win the CPU over the animation."""
    try:
        if WINDOWS:
            import ctypes

            BELOW_NORMAL_PRIORITY_CLASS = 0x4000
            ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),
                                                    BELOW_NORMAL_PRIORITY_CLASS)
        else:
            os.nice(5)
    except (OSError, AttributeError):
        pass


def boyut() -> tuple[int, int]:
    """(columns, lines) of the terminal."""
    size = shutil.get_terminal_size((100, 40))
    return max(1, size.columns), max(1, size.lines)


def gercek_terminal_mi() -> bool:
    return sys.stdin.isatty() and sys.stdout.isatty()


class Klavye:
    """Read keys without blocking while frames play; restores the terminal on exit."""

    def __enter__(self) -> Klavye:
        self._eski = None
        if not WINDOWS and sys.stdin.isatty():
            import termios
            import tty

            self._fd = sys.stdin.fileno()
            self._eski = termios.tcgetattr(self._fd)
            tty.setcbreak(self._fd)
        return self

    def __exit__(self, *exc) -> None:
        if self._eski is not None:
            import termios

            termios.tcsetattr(self._fd, termios.TCSADRAIN, self._eski)

    def bekle(self, saniye: float) -> list[str]:
        """Sleep up to `saniye`, returning early with any keys pressed meanwhile."""
        if WINDOWS:
            return self._bekle_windows(saniye)
        import select

        if self._eski is None:
            time.sleep(max(0.0, saniye))
            return []
        ready, _, _ = select.select([sys.stdin], [], [], max(0.0, saniye))
        if not ready:
            return []
        data = os.read(self._fd, 64).decode("utf-8", "ignore")
        return _unix_tuslari(data)

    @staticmethod
    def _bekle_windows(saniye: float) -> list[str]:
        import msvcrt

        bitis = time.monotonic() + max(0.0, saniye)
        while True:
            if msvcrt.kbhit():
                keys = []
                while msvcrt.kbhit():
                    ch = msvcrt.getwch()
                    if ch in ("\x00", "\xe0"):
                        code = msvcrt.getwch()
                        keys.append({"K": SOL, "M": SAG}.get(code, ""))
                    else:
                        keys.append(_tek_tus(ch))
                return [k for k in keys if k]
            kalan = bitis - time.monotonic()
            if kalan <= 0:
                return []
            time.sleep(min(kalan, 0.01))


def _tek_tus(ch: str) -> str:
    if ch in ("q", "Q", "\x1b", "\x03"):
        return CIKIS
    if ch == " ":
        return BOSLUK
    if ch in ("n", "N", "d", "D", "l", "L"):
        return SAG
    if ch in ("p", "P", "a", "A", "h", "H"):
        return SOL
    return ""


def _unix_tuslari(data: str) -> list[str]:
    keys = []
    i = 0
    while i < len(data):
        if data.startswith("\x1b[C", i) or data.startswith("\x1bOC", i):
            keys.append(SAG)
            i += 3
        elif data.startswith("\x1b[D", i) or data.startswith("\x1bOD", i):
            keys.append(SOL)
            i += 3
        elif data.startswith("\x1b[", i) or data.startswith("\x1bO", i):
            i += 3  # other arrow / function keys: ignore
        else:
            keys.append(_tek_tus(data[i]))
            i += 1
    return [k for k in keys if k]
