import csv
import sys
from collections import Counter
from datetime import datetime, timezone
from itertools import combinations
from birlestir import tekillestir

KAYNAKLAR = ["AFAD", "KANDILLI", "EMSC", "USGS"]


def oku(dosya):
    """Her (kaynak, olay_id) için yalnızca en son sürümü tutar."""
    kayitlar, indeks, revizyon = [], {}, 0
    with open(dosya, newline="", encoding="utf-8") as f:
        for s in csv.DictReader(f):
            kayit = {
                "kaynak": s["kaynak"],
                "olay_id": s.get("olay_id") or "",
                "zaman": datetime.strptime(s["zaman"], "%Y-%m-%dT%H:%M:%S")
                                 .replace(tzinfo=timezone.utc),
                "enlem": float(s["enlem"]), "boylam": float(s["boylam"]),
                "derinlik": float(s["derinlik"]) if s["derinlik"] else None,
                "buyukluk": float(s["buyukluk"]),
                "buyukluk_turu": s.get("buyukluk_turu") or "",
                "yer": s["yer"],
            }
            if kayit["olay_id"]:
                anahtar = (kayit["kaynak"], kayit["olay_id"])
                if anahtar in indeks:
                    kayitlar[indeks[anahtar]] = kayit
                    revizyon += 1
                    continue
                indeks[anahtar] = len(kayitlar)
            kayitlar.append(kayit)
    return kayitlar, revizyon


if __name__ == "__main__":
    dosya = sys.argv[1] if len(sys.argv) > 1 else "data/ham_depremler.csv"
    ham, revizyon = oku(dosya)
    depremler = tekillestir(ham)

    ilk = min(d["zaman"] for d in depremler).strftime("%d.%m.%Y")
    son = max(d["zaman"] for d in depremler).strftime("%d.%m.%Y")
    print(f"Veri aralığı: {ilk} - {son}")
    print(f"Kayıt: {len(ham)} (sonradan revize edilen: {revizyon})"
          f"  ->  Tekil deprem: {len(depremler)}\n")

    print("KAYNAK KAPSAMASI (tekil depremlerin kaçını görmüş)")
    for k in KAYNAKLAR:
        n = sum(1 for d in depremler if k in d["kaynaklar"])
        print(f"  {k:<9}{n:>5}  (%{100 * n / len(depremler):.0f})")

    print("\nBÜYÜKLÜK TÜRLERİ")
    for k in KAYNAKLAR:
        sayac = Counter(r["buyukluk_turu"] or "?" for r in ham if r["kaynak"] == k)
        print(f"  {k:<9}{dict(sayac)}")

    print("\nKAYNAK ÇİFTLERİ ARASI BÜYÜKLÜK FARKI (A - B)")
    print(f"  {'ÇİFT':<20}{'ORTAK':>6}{'ORT. FARK':>11}{'ORT. MUTLAK':>13}{'EN BÜYÜK':>10}")
    for a, b in combinations(KAYNAKLAR, 2):
        farklar = [d["kaynaklar"][a] - d["kaynaklar"][b]
                   for d in depremler
                   if a in d["kaynaklar"] and b in d["kaynaklar"]]
        if not farklar:
            continue
        ort = sum(farklar) / len(farklar)
        mutlak = sum(abs(x) for x in farklar) / len(farklar)
        en_buyuk = max(farklar, key=abs)
        print(f"  {a + ' - ' + b:<20}{len(farklar):>6}{ort:>+11.2f}{mutlak:>13.2f}{en_buyuk:>+10.1f}")

    print("\nKAYNAKLARIN EN ÇOK AYRIŞTIĞI 5 DEPREM")
    ayrisanlar = [d for d in depremler if len(d["kaynaklar"]) >= 2]
    ayrisanlar.sort(key=lambda d: max(d["kaynaklar"].values()) - min(d["kaynaklar"].values()),
                    reverse=True)
    for d in ayrisanlar[:5]:
        fark = max(d["kaynaklar"].values()) - min(d["kaynaklar"].values())
        detay = "  ".join(f"{k} {v:.1f} {d['turler'].get(k, '')}"
                          for k, v in sorted(d["kaynaklar"].items()))
        print(f"  {d['zaman']:%d.%m.%Y %H:%M}  fark {fark:.1f}  {d['yer'][:24]:<24} {detay}")