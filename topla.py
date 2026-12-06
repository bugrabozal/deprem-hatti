from kaynaklar import usgs_cek, emsc_cek, afad_cek, kandilli_cek
from veritabani import baglan, kaydet, toplam_say

if __name__ == "__main__":
    con = baglan()
    for ad, fonksiyon in [("USGS", usgs_cek), ("EMSC", emsc_cek),
                          ("AFAD", afad_cek), ("KANDILLI", kandilli_cek)]:
        kayitlar = fonksiyon()
        yeni = kaydet(con, kayitlar)
        print(f"{ad}: {len(kayitlar)} kayıt çekildi, {yeni} yeni eklendi")
    print(f"Veri tabanında toplam: {toplam_say(con)} kayıt")
    con.close()