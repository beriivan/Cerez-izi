# Çerez İzi - Türkiye Paneli
# Görevi: taranan bütün sitelerin özetini tek sayfada göstermek.

import streamlit as st
import pandas as pd
from cerez_izi.analiz.takipci import tracker_radar_oku
from cerez_izi.analiz.panel import tum_siteler_ozeti,panel_kartlari,yuzde_hesapla,kategorileri_oku, kategori_ozeti

st.title("Türkiye Paneli")


# Tracker Radar listesi büyük, her sayfa yenilemesinde tekrar okumayalım.
@st.cache_data
def liste_yukle():
    return tracker_radar_oku()

 #30 sitenin dosyası büyük, özet hesabını da hatırlasın.
@st.cache_data
def ozetleri_yukle():
    # Yalnızca siteler.csv'deki siteler: deneme taramaları (Temu, Instagram gibi) sayılara karışmasın
    return tum_siteler_ozeti("data/sonuclar", liste_yukle(), kategorileri_oku("data/siteler.csv"))


ozetler = ozetleri_yukle()
kart = panel_kartlari(ozetler)

kart1, kart2, kart3, kart4 = st.columns(4)

kart1.metric("Ölçülen site", kart["olculen_site"])
yuzde =yuzde_hesapla(kart["takipli_site"],kart["olculen_site"])

kart2.metric("Hiçbir şeye tıklamadan takip",f"%{yuzde}")
kart2.caption(f"En az: {kart['olculen_site']} sitenin {kart['takipli_site']} tanesinde")

yuzde = yuzde_hesapla(kart["reddet_takipli_site"], kart["reddet_olculen_site"])
kart3.metric("\"Reddet\" sonrası takip", f"%{yuzde}")
kart3.caption(f"\"Reddet\" ölçülen {kart['reddet_olculen_site']} sitenin {kart['reddet_takipli_site']} tanesinde")

kart4.metric("Site başına ortalama şirket", kart["ortalama_sirket"])
yuzde=yuzde_hesapla(kart["ucuncu_tarafli_site"],kart["olculen_site"])
st.metric("Üçüncü tarafa istek yapan site", f"%{yuzde}")
st.caption("CDN ve yazı tipi gibi takip amaçlı olmayan servisler de dahildir.")


#tabloda sayı avrsa "5 şirket",ölçülmediyse "ölçülmedi" yazıyoruz.

def sayi_yazisi(sayi):
    if sayi is None:
        return "ölçülmedi"
    return f"{sayi} şirket"


#Site tablosu :her satır bir site .
st.subheader("Taranan Siteler")
satirlar = []
for ozet in ozetler:
    satirlar.append({
        "Site": ozet["site"],
        "Hiçbir şeye tıklamadan": sayi_yazisi(ozet["izin_yok"]),
        "\"Reddet\" sonrası": sayi_yazisi(ozet["reddet"]),
        "\"Kabul et\" sonrası": sayi_yazisi(ozet["kabul_et"]),
        "Not": ozet["not"],
    })

st.dataframe(pd.DataFrame(satirlar), hide_index=True)

# Not dağılımı: A'dan E'ye kaç site var?
st.subheader("Gizlilik notu dağılımı")
notlar = pd.Series([o["not"] for o in ozetler]).value_counts()
notlar = notlar.reindex(["A", "B", "C", "D", "E"], fill_value=0)
st.bar_chart(notlar)
st.caption(f"{len(ozetler) - kart['olculen_site']} site ölçülemediği için not verilemedi.")


# Kategori grafiği: hangi tür sitelerde takip daha yaygın?
st.subheader("Kategoriye göre takip")

# Kategorilerin ekranda görünecek Türkçe adları.
KATEGORI_ADLARI = {
    "haber": "Haber",
    "e-ticaret": "E-ticaret",
    "bankacilik": "Bankacılık",
    "egitim": "Eğitim",
    "kamu": "Kamu",
}

kategoriler = kategorileri_oku("data/siteler.csv")
kategori_sayilari = kategori_ozeti(ozetler, kategoriler)

# Her kategori için "takipli site yüzdesi" satırı hazırlıyoruz.
kategori_satirlari = []
for kategori, sayilar in kategori_sayilari.items():
    kategori_satirlari.append({
        "Kategori": KATEGORI_ADLARI.get(kategori, kategori),
        "Takipli site yüzdesi": yuzde_hesapla(sayilar["takipli"], sayilar["olculen"]),
    })

# Kategori adını satır başlığı yapıp çubuk grafiğe veriyoruz.
kategori_df = pd.DataFrame(kategori_satirlari).set_index("Kategori")
st.bar_chart(kategori_df)
st.caption("Hiçbir şeye tıklamadan takipçi şirkete veri giden sitelerin, kategorideki ölçülen sitelere oranı (%).")