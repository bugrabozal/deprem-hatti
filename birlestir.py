from math import radians, sin, cos, asin, sqrt
from kaynaklar import usgs_cek, emsc_cek

ONCELIK = ["AFAD", "KANDILLI", "EMSC", "USGS"] # ana kayıt için tercih sırası


def mesafe_km(enlem1, boylam1, enlem2, boylam2):
    """İki koordinat arasındaki mesafe (haversine formülü)."""
    e1, b1, e2, b2 = map(radians, [enlem1, boylam1, enlem2, boylam2])
    a = sin((e2 - e1) / 2) ** 2 + cos(e1) * cos(e2) * sin((b2 - b1) / 2) ** 2
    return 6371 * 2 * asin(sqrt(a))


def tekillestir(depremler, max_saniye=60, max_km=30):
    gruplar = []
    for d in sorted(depremler, key=lambda x: x["zaman"]):
        for g in gruplar:
            ilk = g[0]
            ayni_zaman = abs((d["zaman"] - ilk["zaman"]).total_seconds()) <= max_saniye
            ayni_yer = mesafe_km(d["enlem"], d["boylam"],
                                 ilk["enlem"], ilk["boylam"]) <= max_km
            yeni_kaynak = all(k["kaynak"] != d["kaynak"] for k in g)
            if ayni_zaman and ayni_yer and yeni_kaynak:
                g.append(d)
                break
        else:
            gruplar.append([d])

    sonuc = []
    for g in gruplar:
        g.sort(key=lambda k: ONCELIK.index(k["kaynak"]))
        ana = g[0]
        sonuc.append({
            "zaman": ana["zaman"],
            "enlem": ana["enlem"],
            "boylam": ana["boylam"],
            "derinlik": ana["derinlik"],
            "yer": ana["yer"],
            "kaynaklar": {k["kaynak"]: k["buyukluk"] for k in g},
            "turler": {k["kaynak"]: k.get("buyukluk_turu", "") for k in g},
            "yerler": [k["yer"] for k in g],
        })
    sonuc.sort(key=lambda x: x["zaman"], reverse=True)
    return sonuc

if __name__ == "__main__":
    ham = usgs_cek() + emsc_cek()
    temiz = tekillestir(ham)
    print(f"Ham kayıt: {len(ham)}  ->  Tekil deprem: {len(temiz)}\n")
    for d in temiz:
        print(d["zaman"].strftime("%m-%d %H:%M:%S"), d["kaynaklar"], d["yer"])