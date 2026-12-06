import re
import time
import requests
from datetime import datetime, timedelta, timezone

KUTU = {"minlatitude": 35, "maxlatitude": 43,
        "minlongitude": 25, "maxlongitude": 45}


def _getir(url, parametreler):
    for deneme in range(1, 4):
        try:
            cevap = requests.get(url, params=parametreler, timeout=15)
            cevap.raise_for_status()
            return cevap.json()
        except requests.exceptions.RequestException as hata:
            print(f"{url} deneme {deneme} başarısız: {hata}")
            time.sleep(5 * deneme)
    return None


def _baslangic(gun):
    t = datetime.now(timezone.utc) - timedelta(days=gun)
    return t.strftime("%Y-%m-%dT%H:%M:%S")


def _tur(metin):
    """Büyüklük türünü büyük harfe çevirir (ml -> ML)."""
    return (metin or "").strip().upper()


def usgs_cek(gun=7, min_mag=3):
    veri = _getir("https://earthquake.usgs.gov/fdsnws/event/1/query", {
        "format": "geojson", "starttime": _baslangic(gun),
        "minmagnitude": min_mag, "orderby": "time", **KUTU})
    if veri is None:
        return []
    sonuc = []
    for k in veri["features"]:
        o = k["properties"]
        boylam, enlem, derinlik = k["geometry"]["coordinates"]
        sonuc.append({
            "kaynak": "USGS",
            "olay_id": k["id"],
            "zaman": datetime.fromtimestamp(o["time"] / 1000, tz=timezone.utc),
            "enlem": enlem, "boylam": boylam, "derinlik": derinlik,
            "buyukluk": o["mag"], "buyukluk_turu": _tur(o.get("magType")),
            "yer": o["place"],
        })
    return sonuc


def emsc_cek(gun=7, min_mag=3):
    veri = _getir("https://www.seismicportal.eu/fdsnws/event/1/query", {
        "format": "json", "starttime": _baslangic(gun),
        "minmagnitude": min_mag, "orderby": "time", **KUTU})
    if veri is None:
        return []
    sonuc = []
    for k in veri["features"]:
        o = k["properties"]
        sonuc.append({
            "kaynak": "EMSC",
            "olay_id": o.get("unid") or k.get("id") or "",
            "zaman": datetime.fromisoformat(o["time"]),
            "enlem": o["lat"], "boylam": o["lon"], "derinlik": o["depth"],
            "buyukluk": o["mag"], "buyukluk_turu": _tur(o.get("magtype")),
            "yer": o["flynn_region"],
        })
    return sonuc


def afad_cek(gun=7, min_mag=3):
    simdi = datetime.now(timezone.utc)
    veri = _getir("https://deprem.afad.gov.tr/apiv2/event/filter", {
        "start": _baslangic(gun),
        "end": simdi.strftime("%Y-%m-%dT%H:%M:%S"),
        "minlat": 35, "maxlat": 43, "minlon": 25, "maxlon": 45,
        "orderby": "timedesc",
    })
    if veri is None:
        return []
    sonuc = []
    for o in veri:
        buyukluk = float(o["magnitude"])
        if buyukluk < min_mag:
            continue
        sonuc.append({
            "kaynak": "AFAD",
            "olay_id": str(o["eventID"]),
            "zaman": datetime.fromisoformat(o["date"]).replace(tzinfo=timezone.utc),
            "enlem": float(o["latitude"]),
            "boylam": float(o["longitude"]),
            "derinlik": float(o["depth"]),
            "buyukluk": buyukluk, "buyukluk_turu": _tur(o.get("type")),
            "yer": o["location"] + (f', {o["country"]}' if o["country"] else ""),
        })
    return sonuc


KANDILLI_SATIR = re.compile(
    r"^(\d{4}\.\d{2}\.\d{2} \d{2}:\d{2}:\d{2})"
    r"\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)"
    r"\s+(.+?)\s{2,}(\S.*)$"
)


def _sayi(metin):
    try:
        return float(metin)
    except ValueError:  # "-.-" gibi boş değerler
        return None


def kandilli_cek(gun=7, min_mag=3):
    url = "http://www.koeri.boun.edu.tr/scripts/lst0.asp"
    metin = None
    for deneme in range(1, 4):
        try:
            cevap = requests.get(url, timeout=20)
            cevap.raise_for_status()
            cevap.encoding = "windows-1254"
            metin = cevap.text
            break
        except requests.exceptions.RequestException as hata:
            print(f"Kandilli deneme {deneme} başarısız: {hata}")
            time.sleep(5 * deneme)
    if metin is None:
        return []

    tsi = timezone(timedelta(hours=3))
    sinir = datetime.now(timezone.utc) - timedelta(days=gun)
    sonuc = []
    for satir in metin.splitlines():
        m = KANDILLI_SATIR.match(satir)
        if not m:
            continue
        tarih, enlem, boylam, derinlik, md, ml, mw, yer, _durum = m.groups()
        # Tercih sırası: Mw, ML, MD
        adaylar = [("MW", _sayi(mw)), ("ML", _sayi(ml)), ("MD", _sayi(md))]
        tur, buyukluk = next(((t, v) for t, v in adaylar if v is not None),
                             (None, None))
        if buyukluk is None or buyukluk < min_mag:
            continue
        zaman = datetime.strptime(tarih, "%Y.%m.%d %H:%M:%S").replace(tzinfo=tsi)
        if zaman < sinir:
            continue
        yer = yer.strip().title()
        if yer.endswith(")") and "deniz" not in yer.lower():
            yer += ", Türkiye"  # parantezde il adı olanlar
        sonuc.append({
            "kaynak": "KANDILLI",
            # Kandilli olay numarası vermiyor: zamandan türetilmiş numara
            "olay_id": "kandilli-" + zaman.astimezone(timezone.utc).strftime("%Y%m%d%H%M%S"),
            "zaman": zaman,
            "enlem": float(enlem), "boylam": float(boylam),
            "derinlik": float(derinlik),
            "buyukluk": buyukluk, "buyukluk_turu": tur,
            "yer": yer,
        })
    return sonuc


if __name__ == "__main__":
    hepsi = usgs_cek() + emsc_cek() + afad_cek() + kandilli_cek()
    hepsi.sort(key=lambda d: d["zaman"], reverse=True)
    for d in hepsi:
        print(d["zaman"].strftime("%m-%d %H:%M:%S"), d["kaynak"],
              d["buyukluk"], d["buyukluk_turu"], d["yer"])