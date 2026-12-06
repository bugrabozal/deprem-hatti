import time
import requests
from datetime import datetime, timedelta, timezone

KUTU = {"minlatitude": 35, "maxlatitude": 43,
        "minlongitude": 25, "maxlongitude": 45}
BAS = (datetime.now(timezone.utc) - timedelta(days=7)).strftime("%Y-%m-%dT%H:%M:%S")


def getir(url, parametreler):
    for deneme in range(1, 4):
        try:
            c = requests.get(url, params=parametreler, timeout=20)
            c.raise_for_status()
            return c.json()
        except requests.exceptions.RequestException as hata:
            print("  deneme", deneme, "başarısız:", hata)
            time.sleep(5 * deneme)
    return None


print("=== USGS ===")
v = getir("https://earthquake.usgs.gov/fdsnws/event/1/query", {
    "format": "geojson", "starttime": BAS, "minmagnitude": 3,
    "orderby": "time", **KUTU})
if v and v["features"]:
    k = v["features"][0]
    print("feature anahtarları:", list(k.keys()))
    print("id:", k.get("id"))
    print("properties anahtarları:", list(k["properties"].keys()))
    print("magType:", k["properties"].get("magType"))

print("\n=== EMSC ===")
v = getir("https://www.seismicportal.eu/fdsnws/event/1/query", {
    "format": "json", "starttime": BAS, "minmagnitude": 3,
    "orderby": "time", **KUTU})
if v and v["features"]:
    k = v["features"][0]
    print("feature anahtarları:", list(k.keys()))
    print("id:", k.get("id"))
    print("properties anahtarları:", list(k["properties"].keys()))
    for alan in ("unid", "magtype", "source_id", "lastupdate"):
        print(f"{alan}:", k["properties"].get(alan))

print("\n=== AFAD ===")
v = getir("https://deprem.afad.gov.tr/apiv2/event/filter", {
    "start": BAS,
    "end": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S"),
    "minlat": 35, "maxlat": 43, "minlon": 25, "maxlon": 45,
    "orderby": "timedesc"})
if v:
    guncellenen = [o for o in v if o.get("isEventUpdate")]
    print("toplam kayıt:", len(v), " isEventUpdate=True olan:", len(guncellenen))
    if guncellenen:
        print("güncellenmiş örnek:", guncellenen[0])
    print("type değerleri:", sorted({o["type"] for o in v}))