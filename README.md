<div align="center">

# terminal-akvaryum

**Terminalinde canlı ASCII sahneleri.**
Palyaço balığından dört mevsime, renkli karakterlerle çizilmiş sekiz kısa animasyon.

[![CI](https://github.com/selmancanklnc/terminal-akvaryum/actions/workflows/ci.yml/badge.svg)](https://github.com/selmancanklnc/terminal-akvaryum/actions/workflows/ci.yml)
[![Lisans: MIT](https://img.shields.io/badge/lisans-MIT-blue.svg)](LICENSE)
![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-3776ab.svg)
![macOS · Windows · Linux](https://img.shields.io/badge/platform-macOS%20%C2%B7%20Windows%20%C2%B7%20Linux-555.svg)

<img src="docs/sahneler/palyaco-baligi.webp" width="260" alt="Palyaço balığı anemonun üzerinde yüzüyor">
<img src="docs/sahneler/kopekbaligi.webp" width="260" alt="Köpekbalığı bir balık sürüsüne yaklaşıyor">
<img src="docs/sahneler/bazalt-kemer.webp" width="260" alt="Batiskaf bazalt bir kemerin altına iniyor">

</div>

## Öne çıkanlar

- **Tek satırla kurulum.** macOS, Windows ve Linux'ta Python kurulu olmasa bile çalışır.
- **Bağımlılık yok.** Oynatıcı yalnızca Python'un standart kütüphanesini kullanır.
- **Bilgisayarı yormaz.** Kareler önceden hesaplanmıştır; oynatırken yalnızca değişen hücreler
  ekrana yazılır ve program düşük öncelikte çalışır.
- **Net görüntü.** Sahneler gerilmez; oranı korunarak ortalanır. Yazı boyutunu büyüttükçe
  ekranı doldurur.
- **Tamamen Türkçe.** Komutlar, yardım, ayarlar ve hata mesajları.

## Kurulum

**macOS ve Linux**

```sh
curl -fsSL https://raw.githubusercontent.com/selmancanklnc/terminal-akvaryum/main/kur.sh | sh
```

**Windows** (PowerShell)

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://raw.githubusercontent.com/selmancanklnc/terminal-akvaryum/main/kur.ps1 | iex"
```

Betik, yoksa [uv](https://docs.astral.sh/uv/) paket yöneticisini kurar, gerekirse uygun bir
Python indirir ve `terminal-akvaryum` komutunu ekler. Kurulumdan sonra yeni bir terminal aç.

<details>
<summary>uv veya pipx ile elle kurulum</summary>

```sh
uv tool install git+https://github.com/selmancanklnc/terminal-akvaryum
# ya da
pipx install git+https://github.com/selmancanklnc/terminal-akvaryum
```

</details>

## Kullanım

```sh
terminal-akvaryum            # favori sahneyi oynatır
terminal-akvaryum 3          # 3 numaralı sahneyi oynatır
terminal-akvaryum gezinti    # bütün sahneleri sırayla oynatır
terminal-akvaryum liste      # sahneleri listeler
terminal-akvaryum sec        # favori sahneyi seçer
terminal-akvaryum -h         # yardım
```

| Oynatırken | |
| --- | --- |
| <kbd>←</kbd> / <kbd>→</kbd> | Önceki / sonraki sahne |
| <kbd>Boşluk</kbd> | Duraklat / devam et |
| <kbd>q</kbd> veya <kbd>Esc</kbd> | Çık |

| Seçenek | |
| --- | --- |
| `--bir-kez` | Sahneyi bir kez oynatıp çıkar (varsayılan: döngü) |
| `--buyut` | Küçük sahneyi pencereyi dolduracak kadar büyütür |
| `--surum` | Sürümü gösterir |

Favori sahne `~/.config/terminal-akvaryum/ayarlar.json` dosyasında
(Windows: `%APPDATA%\terminal-akvaryum\ayarlar.json`) saklanır.

## Sahneler

| | Sahne | Süre |
| --- | --- | --- |
| <img src="docs/sahneler/palyaco-baligi.webp" width="120" alt=""> | **1 · Palyaço Balığı ve Anemon**<br>Kuyruğuyla suyu iten bir palyaço balığı; dokunduğu anemon kolları bükülüp ışıldar. | 22 sn |
| <img src="docs/sahneler/denizanasi.webp" width="120" alt=""> | **2 · Denizanası Kalbi**<br>İki denizanası sarmal çizerek yükselir; yandan bakınca gövdeleri bir kalp oluşturur. | 20 sn |
| <img src="docs/sahneler/kopekbaligi.webp" width="120" alt=""> | **3 · Köpekbalığı Avı**<br>Bir köpekbalığı 80 balıklık sürüye yaklaşır, sürüden kopan tek balığın peşine düşer. | 20 sn |
| <img src="docs/sahneler/nilufer.webp" width="120" alt=""> | **4 · Nilüfer**<br>Yağmurdan sonra mor bir nilüfer açar; bir bombus arısı konar, yapraktan gölete damla süzülür. | 20 sn |
| <img src="docs/sahneler/kus.webp" width="120" alt=""> | **5 · Ormandaki Kuş**<br>Bir kuş orman tepesinde süzülüp güneşin önünden geçer; kanadının gölgesi sise düşer. | 16 sn |
| <img src="docs/sahneler/dort-mevsim.webp" width="120" alt=""> | **6 · Dört Mevsim**<br>Göl kıyısındaki bir meyve bahçesinde bir yıl: gölet donar, çözülür; elma ağacı yaprak döküp yeniden çiçeklenir. | 42 sn |
| <img src="docs/sahneler/kilic-baligi.webp" width="120" alt=""> | **7 · Kılıç Balığı ve Sardalyalar**<br>Bir kılıç balığı sardalya sürüsünü ikiye böler, birini yakalayıp derinlere yüzer. | 10 sn |
| <img src="docs/sahneler/bazalt-kemer.webp" width="120" alt=""> | **8 · Bazalt Kemer**<br>Kehribar renkli bir batiskaf bazalt bir kemerin altına iner, lambalarıyla karanlık mağarayı tarar. | 20 sn |

## En iyi görüntü için

- **24-bit renk destekleyen bir terminal kullan.** macOS'ta iTerm2, Ghostty, WezTerm ya da güncel
  macOS sürümlerindeki Terminal.app; Windows'ta Windows Terminal. Eski Terminal.app sürümleri 24-bit
  rengi desteklemez, renkler bozuk görünür.
- **Ekranı doldurmak için yazı boyutunu büyüt** (macOS: <kbd>⌘</kbd> <kbd>+</kbd>,
  Windows Terminal: <kbd>Ctrl</kbd> <kbd>+</kbd>). Sahneler 90–144 sütunluk ızgaralardır;
  karakterleri çoğaltarak germek görüntüyü bulanıklaştırır, yazıyı büyütmek ise netliği korur.
  Yine de germek istersen `--buyut` seçeneğini kullan.

## Nasıl çalışır?

Sahneler, [ASCII Lab](https://github.com/sapozhkov/ascii-lab-public) projesindeki fizik ve ışık
simülasyonlarından üretilir. Bu simülasyonlar canlı çalıştırıldığında bir işlemci çekirdeğini
tamamen doldurur, bazıları açılmadan önce dakikalarca hesap yapar ve C/C++ derleyicisi ister.
terminal-akvaryum bu hesabı bir kez, en yüksek kalitede yapar ve sonucu paketler:

1. **Önceden hesaplanmış kareler.** Her sahnenin bütün kareleri `xz` ile sıkıştırılmış bir
   `.akv` paketinde durur (sekiz sahne toplam ~26 MB). Oynatıcı paketi açar ve kareleri sırayla gösterir.
2. **Yalnızca değişen hücreler.** Her karede önceki kareden farklı olan hücreler bulunur ve
   terminale yalnızca onlar gönderilir.
3. **Titreşim sabitleme.** Gözün fark etmeyeceği kadar küçük renk değişimleri (kanal başına
   6/255'e kadar) paket üretilirken sabitlenir. Bu, her karede yeniden çizilen hücre sayısını
   büyük ölçüde azaltır.
4. **Düşük öncelik.** Oynatıcı düşük işlem önceliğiyle çalışır; başka bir iş işlemciye
   ihtiyaç duyduğunda geri çekilir.

Ölçüm (MacBook, 271×62 hücrelik pencere, sistemle gelen Python 3.9): sahneler orijinal kare
hızında oynarken işlemci kullanımı %17–28, terminale giden veri saniyede 250 KB–1,2 MB.
Aynı sahneler canlı simülasyonla bir işlemci çekirdeğinin tamamını kullanır.

## Kaldırma

```sh
terminal-akvaryum kaldir
```

Programı ve ayarlarını onay alarak siler. Kurulum betiğinin eklediği `uv` aracı yerinde kalır;
onu da kaldırmak istersen [uv belgelerine](https://docs.astral.sh/uv/getting-started/installation/#uninstallation)
bak.

## Geliştirme

```sh
git clone https://github.com/selmancanklnc/terminal-akvaryum
cd terminal-akvaryum
python -m unittest discover -s tests -v      # testler
PYTHONPATH=src python -m terminal_akvaryum   # kurmadan çalıştır
```

Kareleri yeniden üretmek için [ASCII Lab](https://github.com/sapozhkov/ascii-lab-public)
deposunun bir kopyası, numpy, Pillow, opencv-python-headless ve bir C derleyicisi gerekir:

```sh
python araclar/kare_uret.py --kaynak ../ascii-lab-public -j 3           # bütün sahneler
python araclar/kare_uret.py --kaynak ../ascii-lab-public kopekbaligi    # tek sahne
python araclar/onizleme.py video kopekbaligi docs/sahneler/kopekbaligi.webp
```

| Klasör | İçerik |
| --- | --- |
| `src/terminal_akvaryum/` | Oynatıcı, komut satırı ve sahne paketleri (`veri/`) |
| `araclar/` | Kare üretimi, titreşim sabitleme ve önizleme araçları |
| `tests/` | Standart kütüphaneyle yazılmış testler |
| `kur.sh`, `kur.ps1` | Tek satırlık kurulum betikleri |
