from pathlib import Path

import pandas as pd
import streamlit as st

KOK = Path(__file__).resolve().parent.parent
MODEL_CSV = KOK / "data" / "model_sonuclari.csv"
TAHMIN_CSV = KOK / "data" / "tahminler.csv"

st.title("Yapay Zeka Destekli Analiz")
st.caption("Bilinmeyen alan adlarının takipçi olup olmadığını tahmin eden model")

if not MODEL_CSV.exists() or not TAHMIN_CSV.exists():
    st.error("model_sonuclari.csv veya tahminler.csv bulunamadı. Önce model.py çalıştırılmalı.")
    st.stop()

sonuclar = pd.read_csv(MODEL_CSV)
tahminler = pd.read_csv(TAHMIN_CSV)

en_iyi = sonuclar.sort_values("makro_f1", ascending=False).iloc[0]
temel = sonuclar.iloc[0]

st.subheader("Model karşılaştırması")
k1, k2, k3 = st.columns(3)
k1.metric("En iyi model", en_iyi["model"])
k2.metric("Makro F1", f"{en_iyi['makro_f1']:.2f}", f"{en_iyi['makro_f1'] - temel['makro_f1']:+.2f} (temel çizgiye göre)")
k3.metric("Tahmin edilen alan adı", len(tahminler))

tablo = sonuclar.rename(columns={
    "model": "Model",
    "precision_takipci": "Kesinlik (takipçi)",
    "recall_takipci": "Duyarlılık (takipçi)",
    "f1_takipci": "F1 (takipçi)",
    "precision_diger": "Kesinlik (diğer)",
    "recall_diger": "Duyarlılık (diğer)",
    "f1_diger": "F1 (diğer)",
    "makro_f1": "Makro F1",
})
st.dataframe(tablo, hide_index=True, width="stretch")
st.bar_chart(sonuclar.set_index("model")["makro_f1"])

st.subheader("Listede olmayan alan adları için tahmin")
st.write(
    "Tracker Radar listesinde bulunmayan alan adlarını model tahmin etti. "
    "Olasılık 1.0'a ne kadar yakınsa model o kadar emin."
)
tahminler["Tahmin"] = tahminler["tahmin"].map({1: "Takipçi", 0: "Diğer"})
secim = st.radio("Göster", ["Hepsi", "Takipçi", "Diğer"], horizontal=True)
if secim != "Hepsi":
    tahminler = tahminler[tahminler["Tahmin"] == secim]
st.dataframe(
    tahminler[["alan_adi", "takipci_olasiligi", "Tahmin"]].rename(
        columns={"alan_adi": "Alan adı", "takipci_olasiligi": "Takipçi olasılığı"}
    ),
    hide_index=True,
    width="stretch",
)


st.subheader("Duyarlılık analizi: 6 CDN daha eklenince")
CDN2_CSV = KOK / "data" / "model_sonuclari_cdn2.csv"
if CDN2_CSV.exists():
    st.write(
        "Takipçi olmayan listesine sitenin kendi sunucusu olan 6 adres daha eklendi "
        "(hurimg.com, sozcucdn.com, milimaj.com, mmst.eu, migrosone.com, mynet.com.tr). "
        "Takipçi olmayan örnek sayısı 29'dan 35'e çıkınca sonuçlar:"
    )
    cdn2 = pd.read_csv(CDN2_CSV).rename(columns={
        "model": "Model",
        "precision_takipci": "Kesinlik (takipçi)",
        "recall_takipci": "Duyarlılık (takipçi)",
        "f1_takipci": "F1 (takipçi)",
        "precision_diger": "Kesinlik (diğer)",
        "recall_diger": "Duyarlılık (diğer)",
        "f1_diger": "F1 (diğer)",
        "makro_f1": "Makro F1",
    })
    st.dataframe(cdn2, hide_index=True, width="stretch")
    st.caption(
        "Eklenen adresler tahmin edilmesi kolay örnekler olduğu için skor yükselmiş olabilir. "
        "Ana sonuç yukarıdaki ilk tablodur."
    )

st.subheader("Sınırlamalar")
st.info(
    "Model küçük bir etiketli veriyle (147 alan adı, 29'u takipçi değil) eğitildi. "
    "Sadece 5 basit özellik kullanıldı. Lojistik regresyon ile LightGBM arasındaki fark küçüktür. "
    "Sonuçlar yaklaşıktır, kesin hüküm değildir."
)
