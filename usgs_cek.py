import requests
from datetime import datetime, timedelta, timezone

URL = "https://earthquake.usgs.gov/fdsnws/event/1/query"

baslangic = datetime.now(timezone.utc) - timedelta(days=30)

parametreler = {
    "format": "geojson",
    "starttime": baslangic.strftime("%Y-%m-%dT%H:%M:%S"),
    "minlatitude": 35,    # Türkiye çevresini kapsayan kutu
    "maxlatitude": 43,
    "minlongitude": 25,
    "maxlongitude": 45,
    "minmagnitude": 3,
    "orderby": "time",
}

cevap = requests.get(URL, params=parametreler, timeout=15)
cevap.raise_for_status()  # hata varsa burada durur
veri = cevap.json()

for kayit in veri["features"]:
    ozellik = kayit["properties"]
    boylam, enlem, derinlik = kayit["geometry"]["coordinates"]
    zaman = datetime.fromtimestamp(ozellik["time"] / 1000, tz=timezone.utc)
    print(zaman, ozellik["mag"], ozellik["place"], enlem, boylam, derinlik)