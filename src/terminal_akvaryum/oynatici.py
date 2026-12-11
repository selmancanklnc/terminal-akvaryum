"""Play frame packs: aspect-true centring, differential redraw, keyboard control."""

from __future__ import annotations

import sys
import time
from collections.abc import Sequence
from operator import itemgetter
from typing import Callable

from . import sahneler, terminal
from .paket import Sahne

DURUM_SURESI = 4.0  # seconds the status bar stays after a scene starts

# Display modes: fill the window, keep the aspect ratio, or keep it and enlarge to fit.
DOLDUR, ORANLI, BUYUT = "doldur", "oranli", "buyut"
_SIYAH = (0, 0, 0)


def _secici(indices: Sequence[int]) -> Callable[[bytes], tuple[int, ...]]:
    """Fast gather of many byte positions (itemgetter runs in C)."""
    if len(indices) == 1:
        only = indices[0]
        return lambda data: (data[only],)
    return itemgetter(*indices)


class Yerlesim:
    """Where a scene's cell grid lands on the screen for one terminal size."""

    def __init__(self, sahne: Sahne, sutun: int, satir: int, mod: str = DOLDUR) -> None:
        self.ekran = (sutun, satir)
        self.sahne = sahne
        self.mod = mod
        alan_s, alan_h = max(1, sutun), max(1, satir - 1)  # last line: status bar
        if mod == DOLDUR:
            # Scenes are portrait reels; filling a landscape window widens them, by design.
            self.genislik, self.yukseklik = alan_s, alan_h
            oran = 1.0
        else:
            oran = min(alan_s / sahne.sutun, alan_h / sahne.satir)
            if mod == ORANLI:
                oran = min(1.0, oran)  # keep every glyph as drawn; only shrink when the window is small
            self.genislik = max(1, min(alan_s, int(sahne.sutun * oran)))
            self.yukseklik = max(1, min(alan_h, int(sahne.satir * oran)))
        self.ust = (alan_h - self.yukseklik) // 2
        self.sol = (alan_s - self.genislik) // 2
        self.kucuk = mod == ORANLI and oran >= 1.0 and (
            alan_s > sahne.sutun * 1.3 or alan_h > sahne.satir * 1.3)
        self.sikisik = mod != DOLDUR and oran < 0.75  # a quarter of the detail or more is lost
        xs = [int((x + 0.5) * sahne.sutun / self.genislik) for x in range(self.genislik)]
        ys = [int((y + 0.5) * sahne.satir / self.yukseklik) for y in range(self.yukseklik)]
        self.satirlar = []
        for y in ys:
            cells = [y * sahne.sutun + x for x in xs]
            colors = [3 * c + k for c in cells for k in range(3)]
            self.satirlar.append((_secici(cells), _secici(colors)))


class Ekran:
    """Draws frames by sending only the cells that changed since the last frame."""

    def __init__(self, cikis) -> None:
        self.cikis = cikis
        self.yerlesim: Yerlesim | None = None
        self.onceki: list | None = None
        self.durum_metni = ""

    def ac(self) -> None:
        self._yaz("\x1b[?1049h\x1b[?25l\x1b[0m\x1b[48;2;0;0;0m\x1b[2J")

    def kapat(self) -> None:
        self._yaz("\x1b[0m\x1b[2J\x1b[?25h\x1b[?1049l")

    def temizle(self) -> None:
        self.onceki = None
        self.durum_metni = ""
        self._yaz("\x1b[0m\x1b[48;2;0;0;0m\x1b[2J")

    def ciz(self, sahne: Sahne, index: int, mod: str = DOLDUR) -> None:
        sutun, satir = terminal.boyut()
        yer = self.yerlesim
        if yer is None or yer.ekran != (sutun, satir) or yer.sahne is not sahne or yer.mod != mod:
            self.yerlesim = yer = Yerlesim(sahne, sutun, satir, mod)
            self.temizle()
        glyphs, ink, paper = sahne.katmanlar(index)
        onceki = self.onceki or [None] * yer.yukseklik
        parcalar: list[str] = []
        fg = bg = None
        for y, (hucre_sec, renk_sec) in enumerate(yer.satirlar):
            g, i, p = hucre_sec(glyphs), renk_sec(ink), renk_sec(paper)
            eski = onceki[y]
            if eski is not None and eski[0] == g and eski[1] == i and eski[2] == p:
                continue
            onceki[y] = (g, i, p)
            imlec = None
            satir_no = yer.ust + y + 1
            for x, karakter in enumerate(g):
                k = 3 * x
                kagit = p[k:k + 3]
                murekkep = i[k:k + 3] if karakter != 32 else None
                if eski is not None and eski[0][x] == karakter and eski[2][k:k + 3] == kagit and (
                        murekkep is None or eski[1][k:k + 3] == murekkep):
                    continue
                if imlec != x:
                    parcalar.append(f"\x1b[{satir_no};{yer.sol + x + 1}H")
                if kagit != bg:
                    bg = kagit
                    parcalar.append(f"\x1b[48;2;{kagit[0]};{kagit[1]};{kagit[2]}m")
                if murekkep is not None and murekkep != fg:
                    fg = murekkep
                    parcalar.append(f"\x1b[38;2;{murekkep[0]};{murekkep[1]};{murekkep[2]}m")
                parcalar.append(chr(karakter))
                imlec = x + 1
        self.onceki = onceki
        if parcalar:
            self._yaz("".join(parcalar))

    def durum(self, metin: str) -> None:
        """Show (or clear, with "") the status line at the bottom of the screen."""
        if metin == self.durum_metni:
            return
        self.durum_metni = metin
        sutun, satir = terminal.boyut()
        metin = metin[:max(0, sutun - 1)]
        self._yaz(f"\x1b[{satir};1H\x1b[0m\x1b[48;2;0;0;0m\x1b[2K\x1b[38;2;150;160;170m{metin}")

    def _yaz(self, metin: str) -> None:
        self.cikis.write(metin)
        self.cikis.flush()


def oynat(liste: Sequence[sahneler.Bilgi], baslangic: int = 0, *, dongu: bool = True,
          gezinti: bool = False, mod: str = DOLDUR, cikis=None) -> None:
    """Play scenes from `liste`; arrows switch scenes, space pauses, q quits."""
    cikis = cikis or sys.stdout
    ekran = Ekran(cikis)
    sira = baslangic % len(liste)
    yuklu: dict[str, Sahne] = {}

    def sahne_al(bilgi: sahneler.Bilgi) -> Sahne:
        if bilgi.kimlik not in yuklu:
            ekran.durum(f" {bilgi.ad} yükleniyor…")
            yuklu.clear()  # keep one decoded scene in memory
            yuklu[bilgi.kimlik] = sahneler.yukle(bilgi)
        return yuklu[bilgi.kimlik]

    with terminal.Klavye() as klavye:
        ekran.ac()
        try:
            while True:
                bilgi = liste[sira]
                sahne = sahne_al(bilgi)
                ekran.temizle()
                baslangic_zamani = time.monotonic()
                duraklama: float | None = None
                gecis = 0
                while True:
                    simdi = time.monotonic()
                    gecen = (duraklama if duraklama is not None else simdi) - baslangic_zamani
                    kare = int(gecen * sahne.fps)
                    if kare >= len(sahne.kareler):
                        if gezinti:
                            gecis = 1
                            break
                        if not dongu:
                            return
                        baslangic_zamani += sahne.sure * (kare // len(sahne.kareler))
                        kare %= len(sahne.kareler)
                    ekran.ciz(sahne, kare, mod)
                    ekran.durum(_durum_metni(bilgi, len(liste), sira, gecen, duraklama is not None,
                                             ekran.yerlesim))
                    bekle = (kare + 1) / sahne.fps - gecen if duraklama is None else 0.1
                    for tus in klavye.bekle(bekle):
                        if tus == terminal.CIKIS:
                            return
                        if tus == terminal.BOSLUK:
                            if duraklama is None:
                                duraklama = time.monotonic()
                            else:
                                baslangic_zamani += time.monotonic() - duraklama
                                duraklama = None
                        elif tus in (terminal.SAG, terminal.SOL):
                            gecis = 1 if tus == terminal.SAG else -1
                    if gecis:
                        break
                sira = (sira + gecis) % len(liste)
        except KeyboardInterrupt:
            pass
        finally:
            ekran.kapat()


def _durum_metni(bilgi: sahneler.Bilgi, toplam: int, sira: int, gecen: float, durdu: bool,
                 yer: Yerlesim | None) -> str:
    if durdu:
        return f" ❚❚ Duraklatıldı · {bilgi.ad} · boşluk: devam · ←/→: sahne · q: çık"
    if gecen > DURUM_SURESI:
        return ""
    metin = f" {sira + 1}/{toplam} {bilgi.ad} · ←/→: sahne · boşluk: duraklat · q: çık"
    if yer is not None and yer.kucuk:
        metin += " · Daha büyük görüntü için yazı boyutunu büyüt (⌘ + / Ctrl +)"
    elif yer is not None and yer.sikisik:
        metin += " · Tüm ayrıntılar için yazı boyutunu küçült (⌘ - / Ctrl -)"
    return metin
