from datetime import timedelta, timezone
from itertools import combinations
from pathlib import Path

import pandas as pd
import streamlit as st

from analiz import oku
from birlestir import tekillestir, ONCELIK

VERI = Path("data/ham_depremler.csv")
GUNLUK = Path("data/kosu_gunlugu.csv")
TSI = timezone(timedelta(hours=3))

st.set_page_config(page_title="Deprem Hattı", layout="wide")


@st.cache_data(ttl=600)
def yukle(dosya):
    ham, revizyon = oku(dosya)
    satirlar, olaylar = [], []
    for d in tekillestir(ham):
        ana = next(k for k in ONCELIK if k in d["kaynaklar"])
        degerler = list(d["kaynaklar"].values())
        satirlar.append({
            "zaman": d["zaman"].astimezone(TSI),
            "buyukluk": d["kaynaklar"][ana],
            "fark": round(max(degerler) - min(degerler), 1),
            "yer": d["yer"],
            "kaynaklar": "  ".join(f"{k} {v:.1f}"
                                   for k, v in sorted(d["kaynaklar"].items())),
            "lat": d["enlem"],
            "lon": d["boylam"],
        })
        olaylar.append(d["kaynaklar"])
    return pd.DataFrame(satirlar), len(ham), revizyon, olaylar


@st.cache_data(ttl=600)
def gunluk_yukle(dosya):
    if not Path(dosya).exists():
        return None
    g = pd.read_csv(dosya)
    if g.empty:
        return None
    g["zaman"] = pd.to_datetime(g["zaman"], utc=True)
    g["aralik_saat"] = g["zaman"].diff().dt.total_seconds() / 3600
    return g


st.title("Deprem Hattı")
st.caption("AFAD, Kandilli, USGS ve EMSC verilerinin birleşik görünümü. "
           "Resmî bir uyarı sistemi değildir.")

df, ham_sayi, revizyon, olaylar = yukle(str(VERI))
g = gunluk_yukle(str(GUNLUK))

if df.empty:
    st.warning("Henüz veri yok.")
    st.stop()

c1, c2, c3, c4 = st.columns(4)
c1.metric("Tekil deprem", len(df))
c2.metric("Ham kayıt", ham_sayi)
c3.metric("Revize edilen kayıt", revizyon)
if g is not None:
    saat = (pd.Timestamp.now(tz="UTC") - g["zaman"].iloc[-1]).total_seconds() / 3600
    c4.metric("Son çalışma", f"{saat:.1f} saat önce")
else:
    c4.metric("Son çalışma", "bilinmiyor")

sekme1, sekme2, sekme3 = st.tabs(["Depremler", "Kaynaklar", "Hat sağlığı"])

# ---------------------------------------------------------------- Depremler
with sekme1:
    min_mag = st.slider("En düşük büyüklük", 3.0, 6.0, 3.0, 0.1)
    gorunen = df[df["buyukluk"] >= min_mag].sort_values("zaman", ascending=False)

    st.subheader(f"Depremler ({len(gorunen)})")
    if gorunen.empty:
        st.info("Bu büyüklükte deprem yok.")
    else:
        tablo = gorunen.copy()
        tablo["Zaman (TSİ)"] = tablo["zaman"].dt.strftime("%d.%m.%Y %H:%M")
        tablo = tablo[["Zaman (TSİ)", "buyukluk", "yer", "kaynaklar", "fark"]]
        tablo.columns = ["Zaman (TSİ)", "Büyüklük", "Yer", "Kaynaklar",
                         "Kaynak farkı"]
        st.dataframe(tablo, hide_index=True)

        st.subheader("Harita")
        st.map(gorunen[["lat", "lon"]])

# ---------------------------------------------------------------- Kaynaklar
with sekme2:
    st.subheader("Hangi kaynak kaç depremi yakaladı?")
    sayac = {k: sum(1 for o in olaylar if k in o) for k in ONCELIK}
    kapsama = pd.DataFrame({"Kaynak": list(sayac),
                            "Deprem sayısı": list(sayac.values())})
    kapsama["Oran (%)"] = (kapsama["Deprem sayısı"] / len(olaylar) * 100) \
        .round(0).astype(int)
    st.bar_chart(kapsama.set_index("Kaynak")["Deprem sayısı"])
    st.dataframe(kapsama, hide_index=True)
    tek = sum(1 for o in olaylar if len(o) == 1)
    st.caption(f"{tek} deprem yalnızca tek kaynakta görüldü.")

    st.subheader("Kaynaklar arası büyüklük farkı")
    farklar = {}
    for o in olaylar:
        for a, b in combinations([k for k in ONCELIK if k in o], 2):
            farklar.setdefault((a, b), []).append(o[a] - o[b])
    satirlar = []
    for (a, b), f in farklar.items():
        satirlar.append({
            "Çift": f"{a} − {b}",
            "Ortak deprem": len(f),
            "Ort. fark": round(sum(f) / len(f), 2),
            "Ort. mutlak fark": round(sum(abs(x) for x in f) / len(f), 2),
            "En büyük fark": round(max(f, key=abs), 1),
        })
    if satirlar:
        st.dataframe(pd.DataFrame(satirlar)
                     .sort_values("Ortak deprem", ascending=False),
                     hide_index=True)
    st.caption("Kaynaklar farklı büyüklük türleri kullanabilir (ML, Mw, mb). "
               "Ortak deprem sayısı azsa farkları kesin sonuç saymayın.")

# -------------------------------------------------------------- Hat sağlığı
with sekme3:
    if g is None:
        st.info("Henüz çalışma günlüğü yok.")
    else:
        basari = (g["durum"] == "ok").mean() * 100
        a1, a2, a3, a4 = st.columns(4)
        a1.metric("Kayıtlı çalışma", len(g))
        a2.metric("Tam başarılı", f"%{basari:.0f}")
        if g["aralik_saat"].notna().any():
            a3.metric("Ort. aralık", f"{g['aralik_saat'].mean():.1f} saat")
            a4.metric("En uzun aralık", f"{g['aralik_saat'].max():.1f} saat")

        if g["aralik_saat"].notna().sum() >= 2:
            st.subheader("Çalışmalar arası süre (saat)")
            st.line_chart(g.set_index("zaman")["aralik_saat"].dropna())
            st.caption("GitHub Actions zamanlanmış çalışmaları garanti saatinde "
                       "başlatmaz, bu yüzden aralıklar saatlik olmayabilir.")

        st.subheader("Son çalışmalar")
        son = g.tail(15).iloc[::-1].copy()
        son["Zaman (TSİ)"] = son["zaman"].dt.tz_convert(TSI) \
            .dt.strftime("%d.%m.%Y %H:%M")
        son["aralik_saat"] = son["aralik_saat"].round(1)
        son = son[["Zaman (TSİ)", "usgs", "emsc", "afad", "kandilli",
                   "yeni", "durum", "aralik_saat"]]
        son.columns = ["Zaman (TSİ)", "USGS", "EMSC", "AFAD", "Kandilli",
                       "Yeni kayıt", "Durum", "Önceki çalışmadan (saat)"]
        st.dataframe(son, hide_index=True)