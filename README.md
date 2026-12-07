# Deprem Hattı

![Deprem verisi topla](https://github.com/bugrabozal/deprem-hatti/actions/workflows/topla.yml/badge.svg)

**Canlı demo:** https://deprem-hatti.streamlit.app/
![Dashboard](docs/dashboard.jpg)

Türkiye ve çevresindeki depremleri dört farklı kurumdan (AFAD, Kandilli, USGS, EMSC) toplayıp tek listede birleştiren, bulutta otomatik, zamanlanmış çalışan ve veriyi biriktiren bir veri hattı.

## Neden?

Aynı deprem, farklı kurumlarda farklı büyüklük, zaman ve konumla yayınlanabiliyor. Her kurum kendi istasyon ağını, yazılımını ve inceleme sürecini kullanıyor. Bu proje:

- kaynakları otomatik toplar,
- aynı depremi tek kayıtta birleştirir,
- **hangi kaynağın ne dediğini** ve hangi büyüklük türünü (ML, Mw, mb...) kullandığını saklar,
- veriyi otomatik biriktirir, bir kaynak depremi sonradan revize ederse geçmişi korur.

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

Aşağıdakiler yalnızca bir haftalık, 23 tekil depremlik örnekten çıkan gözlemlerdir, genelleme değildir. Veri biriktikçe güncellenecek.

- AFAD, Kandilli ve EMSC ortak depremlerde ortalama 0.1-0.2 puan farkla uyumlu.
- Serik (Antalya) depreminde USGS 4.1 (mb), diğer kaynaklar 3.1-3.4 (ML ve Mw) bildirdi. Fark kısmen farklı büyüklük ölçeğinden kaynaklanıyor olabilir.
- USGS bölgedeki küçük depremlerin çoğunu kaydetmiyor.
- Bazı depremleri yalnızca tek bir kaynak görmüş (örneğin Kozan'ı yalnızca AFAD, Mandıra-Sındırgı'yı yalnızca Kandilli).
- Kurumların tercih ettiği ölçek farklı: AFAD ağırlıklı ML, Kandilli ağırlıklı Mw, EMSC neredeyse hep ML kullanıyor.

## Nasıl çalışıyor?

1. **Toplama:** Dört kaynaktan veri çekilir ve ortak bir şekle çevrilir (zaman UTC, enlem, boylam, derinlik, büyüklük, büyüklük türü, olay numarası, yer). Kaynak geçici çökerse (örneğin 502 hatası) 3 kez, artan bekleme süresiyle yeniden denenir.
2. **Saklama:** GitHub Actions saatlik çalışacak şekilde zamanlanmıştır, ancak GitHub zamanlanmış çalışmaları garanti etmediği için pratikte birkaç saatte bir çalışıyor. Gerçek aralıklar data/kosu_gunlugu.csv dosyasında kayıtlıdır. Aynı kayıt ikinci kez yazılmaz. Bir kaynak aynı depremi sonradan değiştirirse (revizyon) eski satır korunur, yeni sürüm ayrı satır olarak eklenir. Push reddedilirse bot deponun güncel hâline geçip yeniden dener.
3. **Birleştirme:** Farklı kaynaklardan gelen ve **60 saniye ve 30 km içinde** olan kayıtlar aynı deprem sayılır. Ana kayıt için tercih sırası: AFAD, Kandilli, EMSC, USGS. Her kaynağın kendi büyüklüğü ayrıca saklanır.
4. **Gösterim ve analiz:** Saatler Türkiye saatine çevrilir. `analiz.py` kaynakların kapsamasını, büyüklük türü dağılımını ve kaynak çiftleri arası farkları hesaplar.

## Veri kalitesi kontrolleri

Her çalışmadan sonra `kalite.py` otomatik çalışır. Bir kontrol başarısız olursa çalışma kırmızı biter.

- Dosya şeması beklenen sütunlarla aynı mı
- Zorunlu alanlar dolu mu
- Her satırda olay numarası ve büyüklük türü var mı
- Koordinat, büyüklük ve derinlik makul aralıkta mı
- Zaman değerleri okunabiliyor mu, gelecekte mi
- Birebir aynı satır var mı
- Bir kaynaktan 72 saattir deprem gelmediyse uyarı
- Çalışma günlüğü (`data/kosu_gunlugu.csv`): son çalışma ne zaman, bir kaynak art arda boş mu dönüyor

Her çalışmanın özeti `data/kosu_gunlugu.csv` dosyasında tutulur. Tek bir kaynak geçici çökerse çalışma yeşil kalır, ama günlüğe "kısmi" olarak işlenir.

## Kaynaklar

| Kaynak | Nasıl alınıyor | Not |
|---|---|---|
| AFAD | JSON API | Herkese açık servis yaklaşık son 10 günü tutuyor |
| Kandilli | Web sayfasından (HTML) | Son 500 olay; Türkiye saatiyle; büyüklükte Mw, ML, MD sırası; olay numarası vermiyor |
| USGS | FDSN API (GeoJSON) | Bölgedeki küçük depremleri az kaydediyor |
| EMSC | FDSN API (JSON) | Sunucu zaman zaman 502 veriyor |

## Çalıştırma

```
pip install -r requirements.txt
python goster.py     # son 7 günün tablosu
python analiz.py     # biriken veriden kaynak karşılaştırması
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
├── analiz.py                     kaynak karşılaştırma analizi
├── depo.py                       CSV'ye kaydetme (bulut)
├── topla_bulut.py                GitHub Actions'ın çalıştırdığı dosya
├── veritabani.py                 DuckDB'ye kaydetme (yerel)
├── topla.py                      yerel toplama
└── requirements.txt
```

## Bilinen sınırlamalar

- "Türkiye / Türkiye çevresi" ayrımı yer adına bakıyor, koordinata değil. Deniz alanlarındaki depremlerde yanılabilir.
- Kandilli olay numarası vermediği için kendi numaramız zamandan türetiliyor. Kandilli zamanı revize ederse aynı deprem iki ayrı olay gibi görünebilir.
- Kaynaklar arası büyüklük farkının ne kadarının farklı ölçekten (ML, Mw, mb), ne kadarının ölçüm farkından geldiği henüz ayrıştırılmadı.
- Kandilli sayfa yapısı değişirse ayrıştırma bozulabilir.
- GitHub Actions zamanlanmış çalışmaları saatlerce geciktirebilir veya atlayabilir. Gözlemlenen aralık 5-8 saat. Bu yüzden revizyon geçmişi yalnızca çalışmalar arasındaki sonuç değişimini yakalar.

## Yol haritası

- [x] USGS, EMSC, AFAD ve Kandilli kaynakları
- [x] Aynı depremi tekilleştirme
- [x] Verileri kaydetmek
- [x] Zamanlanmış otomatik çalıştırmak (GitHub Actions)
- [x] Olay numarası ve büyüklük türünü saklamak, revizyon geçmişini korumak
- [ ] Koordinata göre Türkiye sınırı filtresi
- [ ] Aynı ve farklı büyüklük türleri arasındaki farkı ayrı analiz etmek
- [ ] Fark dashboard'u
- [x] Veri kalitesi testleri ve kaynak çökünce uyarı
- [ ] Docker ile tek komutla kurulum

*Bu bir resmî uyarı sistemi değildir. Veriler gecikmeli gelebilir ve sonradan revize edilebilir. Resmî bilgi için AFAD ve Kandilli Rasathanesi'ni takip edin.*