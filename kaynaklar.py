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
            "zaman": datetime.fromtimestamp(o["time"] / 1000, tz=timezone.utc),
            "enlem": enlem, "boylam": boylam, "derinlik": derinlik,
            "buyukluk": o["mag"], "yer": o["place"],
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
            "zaman": datetime.fromisoformat(o["time"]),
            "enlem": o["lat"], "boylam": o["lon"], "derinlik": o["depth"],
            "buyukluk": o["mag"], "yer": o["flynn_region"],
        })
    return sonuc


if __name__ == "__main__":
    hepsi = usgs_cek() + emsc_cek()
    hepsi.sort(key=lambda d: d["zaman"], reverse=True)
    for d in hepsi:
        print(d["zaman"].strftime("%m-%d %H:%M:%S"), d["kaynak"],
              d["buyukluk"], d["yer"])