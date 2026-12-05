# Deprem Hattı

Türkiye ve çevresindeki depremleri farklı kurumlardan toplayıp tek listede birleştiren veri hattı.

## Neden?

Aynı deprem, farklı kurumlarda farklı büyüklük, zaman ve konumla yayınlanabiliyor. Bu proje kaynakları otomatik toplar, aynı depremi tek kayıtta birleştirir ve **kaynaklar arasındaki farkı** görünür kılar.

## Örnek çıktı

```
TÜRKİYE: 12 deprem
TARİH       SAAT (TSİ)  BÜYÜKLÜK  YER                             KAYNAKLAR
-------------------------------------------------------------------------------------
05.12.2026  08:04:35  3.3       Western Turkey                  EMSC 3.3
04.12.2026  03:57:11  3.4-4.1   Western Turkey                  EMSC 3.4  USGS 4.1
03.12.2026  15:01:42  5.4       Central Turkey                  EMSC 5.4  USGS 5.4
...
```

Aynı depremi iki kaynak farklı büyüklükle bildirdiğinde (örneğin `3.4-4.1`) fark satırda görünür.

## Şu an neler çalışıyor

- USGS ve EMSC'den son 7 günün depremlerini çekme (kaynak çökerse yeniden deneme)
- İki kaynağı ortak formata çevirme
- Aynı depremi tekilleştirme (60 saniye ve 30 km içindeki kayıtlar)
- Saatleri Türkiye saatine çevirip Türkiye ve çevresi olarak ayrı tablolarda gösterme

## Çalıştırma

```
pip install requests
python goster.py
```

## Dosyalar

- `kaynaklar.py`: kaynaklardan veriyi çeker, ortak formata çevirir
- `birlestir.py`: aynı depremi tekilleştirir
- `goster.py`: sonucu tablo olarak yazdırır

## Yol haritası

- [ ] AFAD ve Kandilli kaynaklarını eklemek
- [ ] Koordinata göre Türkiye sınırı filtresi
- [ ] Verileri veri tabanına kaydetmek
- [ ] Her saat otomatik çalıştırmak
- [ ] Kaynaklar arası fark dashboard'u

*Bu bir resmî uyarı sistemi değildir. Resmî bilgi için AFAD ve Kandilli Rasathanesi'ni takip edin.*