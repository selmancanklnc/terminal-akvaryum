# Üçüncü taraf bildirimleri

## ASCII Lab sahneleri

`src/terminal_akvaryum/veri/` altındaki sekiz kare paketi, Aleksandr Sapozhkov'un
[ASCII Lab](https://github.com/sapozhkov/ascii-lab-public) projesindeki sahne kodları
(commit `d6e51e2`) çalıştırılarak üretilmiştir. Üretim adımları `araclar/kare_uret.py`
dosyasındadır. Bu projede yapılan değişiklikler:

- Kareler terminal oynatıcısı için önceden hesaplanıp sıkıştırılmış paketlere dönüştürüldü.
- Kuş sahnesi, orijinal canlı oynatıcının düşük ışın kalitesi yerine video kalitesinde
  üretildi. Kuş ve nilüfer sahneleri, canlı oynatıcının yarı hızı yerine tam kare hızında üretildi.
- Gözle fark edilmeyen renk titremeleri (kanal başına 6/255'e kadar) sabitlendi.

Orijinal kod aşağıdaki MIT lisansı ile yayımlanmıştır:

```text
MIT License

Copyright (c) 2026 Aleksandr Sapozhkov

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and
associated documentation files (the "Software"), to deal in the Software without restriction, including
without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the
following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial
portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT
LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO
EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER
IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE
USE OR OTHER DEALINGS IN THE SOFTWARE.
```

Bu proje ASCII Lab'in resmi bir parçası değildir ve onunla bağlantılı değildir.

## VGA yazı tipi

Kılıç balığı sahnesi, karakterleri SeaBIOS 8×16 VGA yazı tipinin yazdırılabilir ASCII
glifleriyle (32–126) eşleştirir. SeaBIOS bu yazı tiplerini Joseph Gil'in fntcol16
koleksiyonuna dayandırır ve kamu malı olarak tanımlar:
https://github.com/coreboot/seabios/blob/81ec9ec0bcf45df11fb7f98339ec9036b546fca0/vgasrc/vgafonts.c
