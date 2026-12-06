import csv
import os
from datetime import datetime, timezone
from pathlib import Path

# Test için DEPREM_CSV ortam değişkeniyle başka bir dosya verilebilir
DOSYA = Path(os.environ.get("DEPREM_CSV", "data/ham_depremler.csv"))
ALANLAR = ["kaynak", "olay_id", "zaman", "enlem", "boylam", "derinlik",
           "buyukluk", "buyukluk_turu", "yer", "alinma_zamani"]
SAYISAL = ("enlem", "boylam", "derinlik", "buyukluk")
KONTROL = ("zaman", "enlem", "boylam", "derinlik", "buyukluk", "buyukluk_turu")


def _oku():
    """(satırlar, dosyadaki başlık) döndürür. Dosya yoksa ([], None)."""
    if not DOSYA.exists():
        return [], None
    with open(DOSYA, newline="", encoding="utf-8") as f:
        okuyucu = csv.DictReader(f)
        baslik = list(okuyucu.fieldnames or [])
        satirlar = [{a: (s.get(a) or "") for a in ALANLAR} for s in okuyucu]
    return satirlar, baslik


def _yaz(satirlar):
    DOSYA.parent.mkdir(parents=True, exist_ok=True)
    gecici = DOSYA.with_name(DOSYA.name + ".tmp")
    with open(gecici, "w", newline="", encoding="utf-8") as f:
        yazici = csv.DictWriter(f, fieldnames=ALANLAR)
        yazici.writeheader()
        yazici.writerows(satirlar)
    os.replace(gecici, DOSYA)  # yarım yazılmış dosya bırakmaz


def _deger(x):
    return "" if x is None else str(x)


def _satir(d, simdi):
    return {
        "kaynak": d["kaynak"],
        "olay_id": _deger(d.get("olay_id")),
        "zaman": d["zaman"].astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S"),
        "enlem": f'{d["enlem"]:.4f}',
        "boylam": f'{d["boylam"]:.4f}',
        "derinlik": _deger(d["derinlik"]),
        "buyukluk": _deger(d["buyukluk"]),
        "buyukluk_turu": _deger(d.get("buyukluk_turu")),
        "yer": d["yer"],
        "alinma_zamani": simdi,
    }


def _eski_anahtar(s):
    return (s["kaynak"], s["zaman"], s["enlem"], s["boylam"])


def _esit(alan, x, y):
    if alan in SAYISAL:
        try:
            return float(x) == float(y)
        except ValueError:
            return x == y
    return x == y


def kaydet(depremler):
    """Kayıtları dosyaya işler. Sayıları sözlük olarak döndürür:
    yeni: daha önce hiç görülmemiş deprem
    revize: kaynağın sonradan değiştirdiği deprem (yeni satır olarak eklenir)
    tamamlanan: eski (numarasız) satıra olay numarası ve tür eklenmesi
    """
    satirlar, baslik = _oku()
    simdi = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")

    id_satirlari = {}
    eski_satirlar = {}
    for s in satirlar:
        if s["olay_id"]:
            id_satirlari.setdefault((s["kaynak"], s["olay_id"]), []).append(s)
        else:
            eski_satirlar[_eski_anahtar(s)] = s
    tum_anahtarlar = {_eski_anahtar(s) for s in satirlar}

    yeni = revize = tamamlanan = 0
    for d in depremler:
        y = _satir(d, simdi)
        if y["olay_id"]:
            anahtar = (y["kaynak"], y["olay_id"])
            mevcutlar = id_satirlari.get(anahtar, [])
            if any(all(_esit(a, m[a], y[a]) for a in KONTROL) for m in mevcutlar):
                continue  # aynı kayıt zaten var
            if not mevcutlar:
                eski = eski_satirlar.pop(_eski_anahtar(y), None)
                if eski is not None:  # eski satıra numara ve tür ekle
                    eski["olay_id"] = y["olay_id"]
                    eski["buyukluk_turu"] = y["buyukluk_turu"]
                    id_satirlari.setdefault(anahtar, []).append(eski)
                    tamamlanan += 1
                    continue
                yeni += 1
            else:
                revize += 1
            satirlar.append(y)
            id_satirlari.setdefault(anahtar, []).append(y)
            tum_anahtarlar.add(_eski_anahtar(y))
        else:  # olay numarası yoksa eski usul tekilleştirme
            if _eski_anahtar(y) in tum_anahtarlar:
                continue
            satirlar.append(y)
            tum_anahtarlar.add(_eski_anahtar(y))
            yeni += 1

    degisti = yeni or revize or tamamlanan
    if degisti or (baslik is not None and baslik != ALANLAR):
        _yaz(satirlar)
    return {"yeni": yeni, "revize": revize, "tamamlanan": tamamlanan}