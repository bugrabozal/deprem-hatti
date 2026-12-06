from kaynaklar import usgs_cek, emsc_cek, afad_cek, kandilli_cek
from depo import kaydet

if __name__ == "__main__":
    toplam_cekilen = 0
    for ad, fonksiyon in [("USGS", usgs_cek), ("EMSC", emsc_cek),
                          ("AFAD", afad_cek), ("KANDILLI", kandilli_cek)]:
        kayitlar = fonksiyon()
        s = kaydet(kayitlar)
        toplam_cekilen += len(kayitlar)
        print(f"{ad}: {len(kayitlar)} kayıt çekildi | yeni {s['yeni']}, "
              f"revize {s['revize']}, tamamlanan {s['tamamlanan']}")
    if toplam_cekilen == 0:
        raise SystemExit("Hiçbir kaynaktan veri alınamadı")