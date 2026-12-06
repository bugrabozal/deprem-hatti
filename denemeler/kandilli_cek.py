import requests

URL = "http://www.koeri.boun.edu.tr/scripts/lst0.asp"

cevap = requests.get(URL, timeout=20)
cevap.encoding = "windows-1254"  # Türkçe karakterler için
print("Durum kodu:", cevap.status_code)
cevap.raise_for_status()

satirlar = cevap.text.splitlines()
print("Toplam satır:", len(satirlar))
print()

deprem_satirlari = [s for s in satirlar if "2026." in s]
if deprem_satirlari:
    print("Deprem satırı sayısı:", len(deprem_satirlari))
    for s in deprem_satirlari[:10]:
        print(s)
else:
    print("Deprem satırı bulunamadı, ilk 40 satır:")
    for s in satirlar[:40]:
        print(s)