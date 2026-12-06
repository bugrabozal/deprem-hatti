import requests
from datetime import datetime, timedelta, timezone

URL = "https://deprem.afad.gov.tr/apiv2/event/filter"

simdi = datetime.now(timezone.utc)
baslangic = simdi - timedelta(days=7)

parametreler = {
    "start": baslangic.strftime("%Y-%m-%dT%H:%M:%S"),
    "end": simdi.strftime("%Y-%m-%dT%H:%M:%S"),
    "minlat": 35, "maxlat": 43,
    "minlon": 25, "maxlon": 45,
    "orderby": "timedesc",
}

cevap = requests.get(URL, params=parametreler, timeout=20)
print("Durum kodu:", cevap.status_code)
cevap.raise_for_status()
veri = cevap.json()

print("Kayıt sayısı:", len(veri))
print()
if veri:
    print("Alanlar:", list(veri[0].keys()))
    print()
    print("İlk kayıt:", veri[0])