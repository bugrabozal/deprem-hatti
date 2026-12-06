# Deprem Hattı

Türkiye ve çevresindeki depremleri dört farklı kurumdan (AFAD, Kandilli, USGS, EMSC) toplayıp tek listede birleştiren, her saat bulutta otomatik çalışan ve veriyi biriktiren bir veri hattı.

## Neden?

Aynı deprem, farklı kurumlarda farklı büyüklük, zaman ve konumla yayınlanabiliyor. Her kurum kendi istasyon ağını, yazılımını ve inceleme sürecini kullanıyor. Bu proje:

- kaynakları otomatik toplar,
- aynı depremi tek kayıtta birleştirir,
- **hangi kaynağın ne dediğini** saklayıp farkı görünür kılar,
- veriyi her saat biriktirir.

Birikim önemli: AFAD'ın herkese açık servisi yalnızca yakın geçmişi (yaklaşık son 10 gün), Kandilli ise yalnızca son 500 olayı veriyor. Düzenli toplanmazsa geçmiş kayboluyor.

## Örnek çıktı

`python goster.py` çıktısından bir bölüm (son 7 gün, büyüklük 3 ve üzeri):

```
TARİH       SAAT (TSİ)  BÜYÜKLÜK  YER                          KAYNAKLAR
--------------------------------------------------------------------------------------------------
04.12.2026  03:57:12    3.1-4.1   Serik (Antalya), Türkiye     AFAD 3.1  EMSC 3.4  KANDILLI 3.4  USGS 4.1
03.12.2026  15:01:40    5.4-5.5   İskilip (Çorum), Türkiye     AFAD 5.5  EMSC 5.4  KANDILLI 5.5  USGS 5.4
02.12.2026  09:41:36    3.0       Mandira-Sindirgi (Balikesir) KANDILLI 3.0
30.11.2026  09:25:55    3.0       Kozan (Adana), Türkiye       AFAD 3.0
```

Aynı depremi kaynaklar farklı büyüklükle bildirdiğinde (örneğin `3.1-4.1`) fark satırda görünür.

## Gözlemler (kısa bir örneklemden)

Aşağıdakiler yalnızca bir haftalık örnekten çıkan gözlemlerdir, genelleme değildir. Veri biriktikçe güncellenecek.

- Çoğu depremde kaynaklar arası fark 0.1-0.2 civarında.
- Serik (Antalya) depreminde fark 1.0'a çıkıyor: AFAD 3.1, EMSC 3.4, Kandilli 3.4, USGS 4.1.
- USGS bölgedeki küçük depremlerin çoğunu kaydetmiyor.
- Bazı depremleri yalnızca tek bir kaynak görmüş (örneğin Kozan'ı yalnızca AFAD, Mandıra-Sındırgı'yı yalnızca Kandilli).
- Serik (Antalya) depreminde USGS 4.1 (mb), diğer kaynaklar 3.1-3.4 (ML ve Mw) bildirdi. Fark kısmen farklı büyüklük ölçeğinden kaynaklanıyor olabilir.

## Nasıl çalışıyor?

1. **Toplama:** Dört kaynaktan veri çekilir ve ortak bir şekle çevrilir (zaman UTC, enlem, boylam, derinlik, büyüklük, yer). Kaynak geçici çökerse (örneğin 502 hatası) 3 kez, artan bekleme süresiyle yeniden denenir.
2. **Birleştirme:** Farklı kaynaklardan gelen ve **60 saniye ve 30 km içinde** olan kayıtlar aynı deprem sayılır. Ana kayıt için tercih sırası: AFAD, Kandilli, EMSC, USGS. Her kaynağın kendi büyüklüğü ayrıca saklanır.
3. **Saklama:** GitHub Actions her saat çalışır ve yeni kayıtları `data/ham_depremler.csv` dosyasına ekler. Aynı kayıt (kaynak, zaman, konum) ikinci kez yazılmaz.
4. **Gösterim:** Saatler Türkiye saatine çevrilir, depremler "Türkiye" ve "Türkiye çevresi" olarak iki tabloda gösterilir.

## Kaynaklar

| Kaynak | Nasıl alınıyor | Not |
|---|---|---|
| AFAD | JSON API | Herkese açık servis yaklaşık son 10 günü tutuyor |
| Kandilli | Web sayfasından (HTML) | Son 500 olay; Türkiye saatiyle; büyüklükte Mw, ML, MD sırası |
| USGS | FDSN API (GeoJSON) | Bölgedeki küçük depremleri az kaydediyor |
| EMSC | FDSN API (JSON) | Sunucu zaman zaman 502 veriyor |

## Çalıştırma

```
pip install -r requirements.txt
python goster.py
```

Bilgisayarda DuckDB'ye kaydetmek için (isteğe bağlı):

```
pip install duckdb
python topla.py
```

## Klasör yapısı

```
deprem-hatti/
├── .github/workflows/topla.yml   saatlik otomatik çalışma (GitHub Actions)
├── data/ham_depremler.csv        biriken veri (bot ekler)
├── denemeler/                    ilk keşif betikleri
├── kaynaklar.py                  dört kaynaktan veri çekme
├── birlestir.py                  tekilleştirme
├── goster.py                     tablo çıktısı
├── depo.py                       CSV'ye kaydetme (bulut)
├── topla_bulut.py                GitHub Actions'ın çalıştırdığı dosya
├── veritabani.py                 DuckDB'ye kaydetme (yerel)
├── topla.py                      yerel toplama
└── requirements.txt
```

## Bilinen sınırlamalar

- "Türkiye / Türkiye çevresi" ayrımı yer adına bakıyor, koordinata değil. Deniz alanlarındaki depremlerde yanılabilir.
- Kandilli olay numarası vermediği için kendi numaramız zamandan türetiliyor. Kandilli zamanı revize ederse aynı deprem iki ayrı olay gibi görünebilir.
- Kandilli sayfa yapısı değişirse ayrıştırma bozulabilir.
- GitHub Actions zamanlaması birkaç dakika kayabilir.

## Yol haritası

- [x] USGS, EMSC, AFAD ve Kandilli kaynakları
- [x] Aynı depremi tekilleştirme
- [x] Verileri kaydetmek
- [x] Her saat otomatik çalıştırmak (GitHub Actions)
- [ ] Koordinata göre Türkiye sınırı filtresi
- [x] Büyüklük türünü (ML, Mw) saklamak
- [ ] Kaynaklar arası fark analizi
- [ ] Fark dashboard'u
- [ ] Veri kalitesi testleri ve kaynak çökünce uyarı
- [ ] Docker ile tek komutla kurulum

*Bu bir resmî uyarı sistemi değildir. Veriler gecikmeli gelebilir ve sonradan revize edilebilir. Resmî bilgi için AFAD ve Kandilli Rasathanesi'ni takip edin.*