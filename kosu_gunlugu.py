import csv
import os
from datetime import datetime, timezone
from pathlib import Path

# Test için DEPREM_GUNLUK ortam değişkeniyle başka bir dosya verilebilir
DOSYA = Path(os.environ.get("DEPREM_GUNLUK", "data/kosu_gunlugu.csv"))
ALANLAR = ["zaman", "usgs", "emsc", "afad", "kandilli", "yeni", "revize",
           "tamamlanan", "sure_sn", "bos_kaynaklar", "durum"]


def yaz(cekilen, ozet, sure_sn):
    """Bir çalışmanın özetini günlüğe ekler. Durumu ('ok', 'kismi', 'hata') döndürür.
    cekilen: {"USGS": 2, ...}   ozet: {"yeni": .., "revize": .., "tamamlanan": ..}
    """
    bos = [k for k, n in cekilen.items() if n == 0]
    if not bos:
        durum = "ok"
    elif len(bos) == len(cekilen):
        durum = "hata"
    else:
        durum = "kismi"
    satir = {
        "zaman": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S"),
        "usgs": cekilen.get("USGS", 0), "emsc": cekilen.get("EMSC", 0),
        "afad": cekilen.get("AFAD", 0), "kandilli": cekilen.get("KANDILLI", 0),
        "yeni": ozet["yeni"], "revize": ozet["revize"],
        "tamamlanan": ozet["tamamlanan"],
        "sure_sn": round(sure_sn, 1),
        "bos_kaynaklar": "+".join(bos),
        "durum": durum,
    }
    DOSYA.parent.mkdir(parents=True, exist_ok=True)
    yeni_dosya = not DOSYA.exists()
    with open(DOSYA, "a", newline="", encoding="utf-8") as f:
        yazici = csv.DictWriter(f, fieldnames=ALANLAR)
        if yeni_dosya:
            yazici.writeheader()
        yazici.writerow(satir)
    return durum