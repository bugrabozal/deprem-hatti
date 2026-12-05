from datetime import timezone, timedelta
from kaynaklar import usgs_cek, emsc_cek
from birlestir import tekillestir

TSI = timezone(timedelta(hours=3))  # Türkiye saati (UTC+3)


def turkiye_mi(deprem):
    """Yer adlarından biri Türkiye'yi içeriyorsa True."""
    return any("turkey" in y.lower() or "türkiye" in y.lower()
               for y in deprem["yerler"])


def buyukluk_metni(kaynaklar):
    degerler = sorted(kaynaklar.values())
    if degerler[0] == degerler[-1]:
        return f"{degerler[0]:.1f}"
    return f"{degerler[0]:.1f}-{degerler[-1]:.1f}"


def kaynak_metni(kaynaklar):
    return "  ".join(f"{k} {v:.1f}" for k, v in sorted(kaynaklar.items()))


def tablo_yaz(baslik, depremler):
    print(f"\n{baslik}: {len(depremler)} deprem")
    print(f"{'TARİH':<12}{'SAAT (TSİ)':<12}{'BÜYÜKLÜK':<10}{'YER':<32}KAYNAKLAR")
    print("-" * 85)
    for d in depremler:
        yerel = d["zaman"].astimezone(TSI)
        print(f"{yerel:%d.%m.%Y}  {yerel:%H:%M:%S}  "
              f"{buyukluk_metni(d['kaynaklar']):<10}"
              f"{d['yer'].title():<32}{kaynak_metni(d['kaynaklar'])}")


if __name__ == "__main__":
    ham = usgs_cek() + emsc_cek()
    hepsi = tekillestir(ham)

    turkiye = [d for d in hepsi if turkiye_mi(d)]
    cevre = [d for d in hepsi if not turkiye_mi(d)]

    print("Son 7 gün, büyüklük 3 ve üzeri")
    tablo_yaz("TÜRKİYE", turkiye)
    tablo_yaz("TÜRKİYE ÇEVRESİ (komşu ülkeler ve deniz alanları)", cevre)