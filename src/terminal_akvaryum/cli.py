"""terminal-akvaryum command line (Turkish)."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

from . import __version__, sahneler, terminal

KOMUT = "terminal-akvaryum"

YARDIM = f"""\
Terminalinde canlı ASCII sahneleri: palyaço balığından dört mevsime sekiz kısa animasyon.

Oynatma:
  {KOMUT}                 favori sahneyi oynatır (q ile çık)
  {KOMUT} 3               3 numaralı sahneyi oynatır
  {KOMUT} kopekbaligi     sahneyi adıyla oynatır
  {KOMUT} gezinti         bütün sahneleri sırayla oynatır

Oynatırken:
  ← / →        önceki / sonraki sahne
  boşluk       duraklat / devam et
  q veya Esc   çık

Sahneler ve ayar:
  {KOMUT} liste           sahneleri listeler (★ favori)
  {KOMUT} sec             favori sahneyi seçer
  {KOMUT} sec 4           4 numaralı sahneyi favori yapar

Seçenekler:
  --bir-kez    sahneyi bir kez oynatıp çıkar (varsayılan: döngü)
  --oranli     tam ekran yerine sahnenin oranını koruyup ortalar
  --buyut      oranı korur ve sahneyi pencereye sığacak kadar büyütür
  --surum      sürümü gösterir

Kaldırma:
  {KOMUT} kaldir          programı ve ayarlarını onay alarak siler

Sahneler varsayılan olarak bütün pencereyi doldurur. Sahneler dikey
çekildiği için yatay bir pencerede genişlemiş görünür; özgün oran
için --oranli kullan ve yazı boyutunu büyüt (macOS: ⌘ +, Windows
Terminal: Ctrl +).
"""


def ayar_dosyasi() -> Path:
    if terminal.WINDOWS:
        base = Path(os.environ.get("APPDATA") or Path.home() / "AppData" / "Roaming")
    else:
        base = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
    return base / KOMUT / "ayarlar.json"


def ayarlari_oku() -> dict:
    try:
        return json.loads(ayar_dosyasi().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def ayarlari_yaz(ayarlar: dict) -> None:
    path = ayar_dosyasi()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(ayarlar, ensure_ascii=False, indent=2), encoding="utf-8")


def favori(liste: tuple[sahneler.Bilgi, ...]) -> sahneler.Bilgi:
    kayitli = sahneler.bul(str(ayarlari_oku().get("favori", "")))
    return kayitli if kayitli in liste else liste[0]


def listele(liste: tuple[sahneler.Bilgi, ...]) -> None:
    fav = favori(liste)
    for bilgi in liste:
        isaret = "★" if bilgi == fav else " "
        print(f" {isaret} {bilgi.numara}  {bilgi.ad:<28} {bilgi.kimlik}")
        print(f"      {bilgi.aciklama}")


def sec(liste: tuple[sahneler.Bilgi, ...], secim: str | None) -> int:
    if secim is None:
        listele(liste)
        try:
            secim = input("\nFavori sahne numarası (Enter: değiştirme): ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if not secim:
            return 0
    bilgi = sahneler.bul(secim)
    if bilgi is None or bilgi not in liste:
        print(f"'{secim}' diye bir sahne yok. Sahneleri görmek için: {KOMUT} liste", file=sys.stderr)
        return 2
    ayarlar = ayarlari_oku()
    ayarlar["favori"] = bilgi.kimlik
    ayarlari_yaz(ayarlar)
    print(f"Favori sahne: {bilgi.ad}. Oynatmak için: {KOMUT}")
    return 0


def _kaldirma_komutu() -> list[str] | None:
    # Each tool leaves a receipt in the environment it created; the path itself is configurable.
    prefix = Path(sys.prefix)
    if (prefix / "uv-receipt.toml").is_file():
        uv = shutil.which("uv")
        return [uv, "tool", "uninstall", KOMUT] if uv else None
    if (prefix / "pipx_metadata.json").is_file():
        pipx = shutil.which("pipx")
        return [pipx, "uninstall", KOMUT] if pipx else None
    try:
        import pip  # noqa: F401
    except ImportError:
        return None
    return [sys.executable, "-m", "pip", "uninstall", "-y", KOMUT]


def kaldir() -> int:
    komut = _kaldirma_komutu()
    ayar_klasoru = ayar_dosyasi().parent
    print("Şunlar silinecek:")
    print(f"  program: {KOMUT} {__version__}")
    print(f"  ayarlar: {ayar_klasoru}")
    try:
        cevap = input("Devam edilsin mi? [e/H]: ").strip().lower()
    except (EOFError, KeyboardInterrupt):
        cevap = ""
    if cevap not in ("e", "evet", "y", "yes"):
        print("Vazgeçildi, hiçbir şey silinmedi.")
        return 0
    shutil.rmtree(ayar_klasoru, ignore_errors=True)
    if komut is None:
        print("Ayarlar silindi. Kurulum aracı bulunamadı; programı kurduğun araçla kaldır "
              f"(örneğin: uv tool uninstall {KOMUT}).", file=sys.stderr)
        return 1
    if terminal.WINDOWS:
        # A running .exe cannot delete itself on Windows: finish the job after this process exits.
        satir = subprocess.list2cmdline(komut)
        subprocess.Popen(f'cmd /c "timeout /t 2 /nobreak >nul & {satir}"', shell=True,
                         creationflags=0x00000008 | 0x00000200)  # DETACHED_PROCESS | NEW_PROCESS_GROUP
        print("Kaldırılıyor… Birkaç saniye içinde tamamlanır.")
        return 0
    sonuc = subprocess.run(komut)
    if sonuc.returncode == 0:
        print("Kaldırıldı. Yeniden kurmak için README'deki tek satırlık komutu kullanabilirsin.")
    return sonuc.returncode


def main(argv: list[str] | None = None) -> int:
    terminal.hazirla()
    parser = argparse.ArgumentParser(
        prog=KOMUT, usage=f"{KOMUT} [sahne | gezinti | liste | sec [sahne] | kaldir] [seçenekler]",
        description=YARDIM, formatter_class=argparse.RawDescriptionHelpFormatter, add_help=False)
    parser.add_argument("komut", nargs="?", help=argparse.SUPPRESS)
    parser.add_argument("deger", nargs="?", help=argparse.SUPPRESS)
    parser.add_argument("-h", "--help", "--yardim", action="help", help=argparse.SUPPRESS)
    parser.add_argument("--bir-kez", action="store_true", help=argparse.SUPPRESS)
    gorunum = parser.add_mutually_exclusive_group()
    gorunum.add_argument("--oranli", action="store_true", help=argparse.SUPPRESS)
    gorunum.add_argument("--buyut", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--surum", "--version", action="version", version=f"{KOMUT} {__version__}",
                        help=argparse.SUPPRESS)
    args = parser.parse_args(argv)

    liste = sahneler.mevcut()
    if not liste:
        print("Kurulu sahne bulunamadı; kurulum eksik olabilir. Yeniden kurmayı dene.", file=sys.stderr)
        return 1
    if args.komut == "liste":
        listele(liste)
        return 0
    if args.komut == "sec":
        return sec(liste, args.deger)
    if args.komut == "kaldir":
        return kaldir()

    gezinti = args.komut == "gezinti"
    if args.komut and not gezinti:
        bilgi = sahneler.bul(args.komut)
        if bilgi is None or bilgi not in liste:
            parser.error(f"'{args.komut}' diye bir sahne ya da komut yok. Yardım için: {KOMUT} -h")
    else:
        bilgi = favori(liste)

    if not terminal.gercek_terminal_mi():
        print("Sahneler bir terminal penceresinde oynatılır; çıktı yönlendirilemez.", file=sys.stderr)
        return 1
    terminal.onceligi_dusur()
    from . import oynatici

    mod = oynatici.BUYUT if args.buyut else oynatici.ORANLI if args.oranli else oynatici.DOLDUR
    oynatici.oynat(liste, liste.index(bilgi), dongu=not args.bir_kez, gezinti=gezinti, mod=mod)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
