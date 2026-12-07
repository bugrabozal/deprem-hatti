import csv
import sys
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

BEKLENEN_BASLIK = ["kaynak", "olay_id", "zaman", "enlem", "boylam", "derinlik",
                   "buyukluk", "buyukluk_turu", "yer", "alinma_zamani"]
ZORUNLU = ["kaynak", "zaman", "enlem", "boylam", "buyukluk", "yer", "alinma_zamani"]
SESSIZLIK_SAAT = 72  # bir kaynaktan bu kadar saattir deprem gelmediyse uyar


class Rapor:
    def __init__(self):
        self.satirlar = []

    def ekle(self, seviye, mesaj):
        self.satirlar.append((seviye, mesaj))

    def say(self, seviye):
        return sum(1 for s, _ in self.satirlar if s == seviye)

    def yazdir(self):
        print("VERİ KALİTESİ RAPORU\n")
        for seviye, mesaj in self.satirlar:
            print(f"[{seviye}]".ljust(9) + mesaj)
        print(f"\nSonuç: {self.say('HATA')} hata, {self.say('UYARI')} uyarı")


def zaman_oku(metin):
    return datetime.strptime(metin, "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)


def kontrol_et(dosya):
    r = Rapor()
    with open(dosya, newline="", encoding="utf-8") as f:
        okuyucu = csv.DictReader(f)
        baslik = list(okuyucu.fieldnames or [])
        satirlar = [{a: (s.get(a) or "").strip() for a in BEKLENEN_BASLIK}
                    for s in okuyucu]

    # 1) Şema
    if baslik != BEKLENEN_BASLIK:
        r.ekle("HATA", f"Şema: beklenmeyen sütunlar: {baslik}")
        return r
    r.ekle("OK", f"Şema doğru, {len(satirlar)} satır okundu")

    # 2) Zorunlu alanlar dolu mu
    eksik = Counter()
    for s in satirlar:
        for a in ZORUNLU:
            if not s[a]:
                eksik[a] += 1
    if eksik:
        r.ekle("HATA", "Zorunlu alan boş: " +
               ", ".join(f"{a} ({n} satır)" for a, n in eksik.items()))
    else:
        r.ekle("OK", "Zorunlu alanların hepsi dolu")

    # 3) Olay numarası ve büyüklük türü
    id_yok = sum(1 for s in satirlar if not s["olay_id"])
    tur_yok = sum(1 for s in satirlar if s["olay_id"] and not s["buyukluk_turu"])
    if id_yok or tur_yok:
        r.ekle("UYARI", f"Olay numarası olmayan: {id_yok}, "
                        f"büyüklük türü olmayan: {tur_yok} satır")
    else:
        r.ekle("OK", "Tüm satırlarda olay numarası ve büyüklük türü var")

    # 4) Değer aralıkları (Kandilli'ye kutu filtresi uygulamadığımız için koordinat gevşek)
    hatali = Counter()
    for s in satirlar:
        try:
            enlem, boylam, mag = float(s["enlem"]), float(s["boylam"]), float(s["buyukluk"])
        except ValueError:
            hatali["sayı okunamadı"] += 1
            continue
        if not (20 <= enlem <= 50 and 10 <= boylam <= 60):
            hatali["koordinat makul bölgenin dışında"] += 1
        if not 0 < mag < 10:
            hatali["büyüklük 0-10 aralığının dışında"] += 1
        if s["derinlik"]:
            try:
                if not 0 <= float(s["derinlik"]) <= 700:
                    hatali["derinlik 0-700 km dışında"] += 1
            except ValueError:
                hatali["derinlik okunamadı"] += 1
    if hatali:
        r.ekle("HATA", "Geçersiz değer: " +
               ", ".join(f"{a} ({n} satır)" for a, n in hatali.items()))
    else:
        r.ekle("OK", "Koordinat, büyüklük ve derinlik değerleri makul aralıkta")

    # 5) Zaman değerleri
    simdi = datetime.now(timezone.utc)
    zaman_hatasi = gelecek = 0
    son = {}
    for s in satirlar:
        try:
            z, a = zaman_oku(s["zaman"]), zaman_oku(s["alinma_zamani"])
        except ValueError:
            zaman_hatasi += 1
            continue
        if z > simdi + timedelta(minutes=10) or z > a + timedelta(minutes=10):
            gelecek += 1
        if s["kaynak"] not in son or z > son[s["kaynak"]]:
            son[s["kaynak"]] = z
    if zaman_hatasi or gelecek:
        r.ekle("HATA", f"Zaman: okunamayan {zaman_hatasi}, gelecekte görünen {gelecek} satır")
    else:
        r.ekle("OK", "Zaman değerleri okunabiliyor ve gelecekte değil")

    # 6) Birebir aynı satırlar
    sayac = Counter((s["kaynak"], s["olay_id"], s["zaman"], s["enlem"], s["boylam"],
                     s["buyukluk"], s["buyukluk_turu"]) for s in satirlar)
    kopya = sum(n - 1 for n in sayac.values() if n > 1)
    if kopya:
        r.ekle("HATA", f"Birebir aynı {kopya} satır var")
    else:
        r.ekle("OK", "Birebir aynı satır yok")

    # 7) Kaynak sessizliği
    for kaynak in ("AFAD", "KANDILLI", "EMSC", "USGS"):
        if kaynak not in son:
            r.ekle("UYARI", f"{kaynak}: hiç kayıt yok")
            continue
        saat = (simdi - son[kaynak]).total_seconds() / 3600
        if kaynak != "USGS" and saat > SESSIZLIK_SAAT:
            r.ekle("UYARI", f"{kaynak}: son deprem {saat:.0f} saat önce, kaynak sessiz kalmış olabilir")
        else:
            r.ekle("OK", f"{kaynak}: son deprem {saat:.0f} saat önce")
    return r


def gunluk_kontrol(r, dosya):
    if not dosya.exists():
        r.ekle("UYARI", "Çalışma günlüğü bulunamadı (kosu_gunlugu.csv)")
        return
    with open(dosya, newline="", encoding="utf-8") as f:
        kosular = list(csv.DictReader(f))
    if not kosular:
        r.ekle("UYARI", "Çalışma günlüğü boş")
        return

    try:
        saat = (datetime.now(timezone.utc)
                - zaman_oku(kosular[-1]["zaman"])).total_seconds() / 3600
    except (ValueError, KeyError):
        r.ekle("HATA", "Çalışma günlüğündeki zaman okunamadı")
        return
    if saat > 12:
        r.ekle("UYARI", f"Son çalışma {saat:.1f} saat önce, otomatik toplama durmuş olabilir")
    else:
        r.ekle("OK", f"Son çalışma {saat * 60:.0f} dakika önce")

    ok = sum(1 for k in kosular if k["durum"] == "ok")
    r.ekle("OK", f"Günlükteki {len(kosular)} çalışmanın %{100 * ok / len(kosular):.0f}'inde "
                 f"tüm kaynaklar veri döndürdü")

    son3 = kosular[-3:]
    if len(son3) == 3:
        for kaynak in ("AFAD", "KANDILLI", "EMSC"):
            if all(kaynak in (k["bos_kaynaklar"] or "").split("+") for k in son3):
                r.ekle("UYARI", f"{kaynak}: son 3 çalışmada art arda boş döndü")

if __name__ == "__main__":
    dosya = sys.argv[1] if len(sys.argv) > 1 else "data/ham_depremler.csv"
    rapor = kontrol_et(dosya)
    gunluk_kontrol(rapor, Path(dosya).with_name("kosu_gunlugu.csv"))
    rapor.yazdir()
    sys.exit(1 if rapor.say("HATA") else 0)