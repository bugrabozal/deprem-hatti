import csv
from datetime import datetime, timezone
from pathlib import Path

DOSYA = Path("data/ham_depremler.csv")
ALANLAR = ["kaynak", "zaman", "enlem", "boylam", "derinlik",
           "buyukluk", "yer", "alinma_zamani"]


def _anahtar(satir):
    return (satir["kaynak"], satir["zaman"], satir["enlem"], satir["boylam"])


def kaydet(depremler):
    """Yeni kayıtları CSV'ye ekler, olanları atlar. Eklenen sayısını döndürür."""
    DOSYA.parent.mkdir(exist_ok=True)
    yeni_dosya = not DOSYA.exists()
    mevcut = set()
    if not yeni_dosya:
        with open(DOSYA, newline="", encoding="utf-8") as f:
            for satir in csv.DictReader(f):
                mevcut.add(_anahtar(satir))

    simdi = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")
    eklenen = 0
    with open(DOSYA, "a", newline="", encoding="utf-8") as f:
        yazici = csv.DictWriter(f, fieldnames=ALANLAR)
        if yeni_dosya:
            yazici.writeheader()
        for d in depremler:
            satir = {
                "kaynak": d["kaynak"],
                "zaman": d["zaman"].astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S"),
                "enlem": f'{d["enlem"]:.4f}',
                "boylam": f'{d["boylam"]:.4f}',
                "derinlik": d["derinlik"],
                "buyukluk": d["buyukluk"],
                "yer": d["yer"],
                "alinma_zamani": simdi,
            }
            if _anahtar(satir) in mevcut:
                continue
            mevcut.add(_anahtar(satir))
            yazici.writerow(satir)
            eklenen += 1
    return eklenen