import requests
import time
from datetime import datetime, timedelta, timezone

URL = "https://www.seismicportal.eu/fdsnws/event/1/query"

baslangic = datetime.now(timezone.utc) - timedelta(days=7)

parametreler = {
    "format": "json",
    "starttime": baslangic.strftime("%Y-%m-%dT%H:%M:%S"),
    "minlatitude": 35,
    "maxlatitude": 43,
    "minlongitude": 25,
    "maxlongitude": 45,
    "minmagnitude": 3,
    "orderby": "time",
}

veri = None
for deneme in range(1, 4):
    try:
        cevap = requests.get(URL, params=parametreler, timeout=15)
        cevap.raise_for_status()
        veri = cevap.json()
        break
    except requests.exceptions.RequestException as hata:
        print(f"Deneme {deneme} başarısız: {hata}")
        time.sleep(5 * deneme)  # 5, 10, 15 saniye bekle

if veri is None:
    print("EMSC şu an yanıt vermiyor, sonra tekrar deneyin.")
    raise SystemExit

# İlk kaydın hangi alanları var, görelim
print(list(veri["features"][0]["properties"].keys()))
print()

for kayit in veri["features"]:
    o = kayit["properties"]
    print(o["time"], o["mag"], o["flynn_region"], o["lat"], o["lon"], o["depth"])