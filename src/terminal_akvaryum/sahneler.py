"""Scene catalogue: Turkish titles and descriptions for the bundled frame packs."""

from __future__ import annotations

from dataclasses import dataclass
from importlib import resources

from . import paket


@dataclass(frozen=True)
class Bilgi:
    numara: int
    kimlik: str
    ad: str
    aciklama: str


KATALOG: tuple[Bilgi, ...] = (
    Bilgi(1, "palyaco-baligi", "Palyaço Balığı ve Anemon",
          "Kuyruğuyla suyu iten bir palyaço balığı; dokunduğu anemon kolları bükülüp ışıldar."),
    Bilgi(2, "denizanasi", "Denizanası Kalbi",
          "İki denizanası sarmal çizerek yükselir; yandan bakınca gövdeleri bir kalp oluşturur."),
    Bilgi(3, "kopekbaligi", "Köpekbalığı Avı",
          "Bir köpekbalığı 80 balıklık sürüye yaklaşır, sürüden kopan tek balığın peşine düşer."),
    Bilgi(4, "nilufer", "Nilüfer",
          "Yağmurdan sonra mor bir nilüfer açar; bir bombus arısı konar, yapraktan gölete damla süzülür."),
    Bilgi(5, "kus", "Ormandaki Kuş",
          "Bir kuş orman tepesinde süzülüp güneşin önünden geçer; kanadının gölgesi sise düşer."),
    Bilgi(6, "dort-mevsim", "Dört Mevsim",
          "Göl kıyısındaki bir meyve bahçesinde bir yıl: gölet donar, çözülür; "
          "elma ağacı yaprak döküp yeniden çiçeklenir."),
    Bilgi(7, "kilic-baligi", "Kılıç Balığı ve Sardalyalar",
          "Bir kılıç balığı sardalya sürüsünü ikiye böler, birini yakalayıp derinlere yüzer."),
    Bilgi(8, "bazalt-kemer", "Bazalt Kemer",
          "Kehribar renkli bir batiskaf bazalt bir kemerin altına iner, lambalarıyla karanlık mağarayı tarar."),
)


def bul(anahtar: str) -> Bilgi | None:
    """Find a scene by number ("3") or id ("kopekbaligi")."""
    anahtar = anahtar.strip().lower()
    for bilgi in KATALOG:
        if anahtar in (str(bilgi.numara), bilgi.kimlik):
            return bilgi
    return None


def mevcut() -> tuple[Bilgi, ...]:
    """Scenes whose frame pack is installed."""
    klasor = resources.files(__package__) / "veri"
    return tuple(b for b in KATALOG if (klasor / f"{b.kimlik}.akv").is_file())


def yukle(bilgi: Bilgi) -> paket.Sahne:
    klasor = resources.files(__package__) / "veri"
    return paket.oku((klasor / f"{bilgi.kimlik}.akv").read_bytes())
