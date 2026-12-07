import time
from kaynaklar import usgs_cek, emsc_cek, afad_cek, kandilli_cek
from depo import kaydet
import kosu_gunlugu

if __name__ == "__main__":
    baslangic = time.time()
    cekilen = {}
    toplam = {"yeni": 0, "revize": 0, "tamamlanan": 0}
    for ad, fonksiyon in [("USGS", usgs_cek), ("EMSC", emsc_cek),
                          ("AFAD", afad_cek), ("KANDILLI", kandilli_cek)]:
        kayitlar = fonksiyon()
        s = kaydet(kayitlar)
        cekilen[ad] = len(kayitlar)
        for anahtar in toplam:
            toplam[anahtar] += s[anahtar]
        print(f"{ad}: {len(kayitlar)} kayıt çekildi | yeni {s['yeni']}, "
              f"revize {s['revize']}, tamamlanan {s['tamamlanan']}")
        if not kayitlar:
            print(f"UYARI: {ad} boş döndü")
    durum = kosu_gunlugu.yaz(cekilen, toplam, time.time() - baslangic)
    print(f"Çalışma durumu: {durum}")
    if durum == "hata":
        raise SystemExit("Hiçbir kaynaktan veri alınamadı")