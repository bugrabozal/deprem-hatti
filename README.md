# Deprem Hattı

Türkiye ve çevresindeki depremleri farklı kurumlardan toplayıp tek listede birleştiren veri hattı.

## Neden?

Aynı deprem, farklı kurumlarda farklı büyüklük, zaman ve konumla yayınlanabiliyor. Bu proje kaynakları otomatik toplar, aynı depremi tek kayıtta birleştirir ve **kaynaklar arasındaki farkı** görünür kılar.

## Örnek çıktı

```
TÜRKİYE: 12 deprem
TARİH       SAAT (TSİ)  BÜYÜKLÜK  YER                                KAYNAKLAR
-------------------------------------------------------------------------------------
04.12.2026  03:57:12    3.1-4.1   Serik (Antalya), Türkiye           AFAD 3.1  EMSC 3.4  USGS 4.1
03.12.2026  16:17:51    3.0-3.1   İskilip (Çorum), Türkiye           AFAD 3.0  EMSC 3.1
...
```

Aynı depremi iki kaynak farklı büyüklükle bildirdiğinde (örneğin `3.4-4.1`) fark satırda görünür.

## Şu an neler çalışıyor

- AFAD, Kandilli, USGS ve EMSC'den son 7 günün depremlerini çekme
- Kaynak geçici çökerse (örneğin 502 hatası) otomatik yeniden deneme
- İki kaynağı ortak formata çevirme
- Aynı depremi tekilleştirme (60 saniye ve 30 km içindeki kayıtlar)
- Saatleri Türkiye saatine çevirip Türkiye ve çevresi olarak ayrı tablolarda gösterme
- GitHub Actions ile her saat otomatik çalışma, veri data/ham_depremler.csv dosyasında birikiyor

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

- [x] AFAD kaynağını eklemek
- [x] Kandilli kaynağını eklemek
- [ ] Koordinata göre Türkiye sınırı filtresi
- [x] Verileri veri tabanına kaydetmek
- [ ] Her saat otomatik çalıştırmak
- [ ] Kaynaklar arası fark dashboard'u

*Bu bir resmî uyarı sistemi değildir. Resmî bilgi için AFAD ve Kandilli Rasathanesi'ni takip edin.*