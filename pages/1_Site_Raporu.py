# Çerez İzi - Site Raporu sayfası
# Görevi: bir tarama JSON dosyasını okuyup sitenin adını ve tarihini göstermek.

import json #Json dosyasını okumak
import pandas as pd         # tablo yapmak için
import streamlit as st #web arayüzü için

st.title("Site Raporu")
# 1) JSON dosyasını aç ve içindekileri "tarama" adlı bir sözlüğe oku
with open ("data/sonuclar/metu.edu.tr.json" , encoding="utf-8") as dosya :
    tarama =json.load(dosya)

# 2) Sitenin adresini ve tarama tarihini ekranda göster
st.write("Site :",tarama["url"])
st.write("Tarih :",tarama["tarih"])

# 3) Hangi durumu göstereceğimizi kullanıcıya seçtir
durum_adlari ={
    "izin_yok":"İzin yok",
    "reddet":"Reddet",
    "kabul_et":"Kabul et",}

secilen= st.sidebar.selectbox(
    "Durum Seç",
    list(durum_adlari.keys()),
#seçenekler: izin_yok, reddet, kabul_et
    format_func=lambda x:durum_adlari[x],)
# 4) Seçilen durumun çerez listesini al ve tabloya çevir
cerezler=tarama["durumlar"][secilen]["cerezler"]
tablo=pd.DataFrame(cerezler)
# 5) Başlık ve tabloyu göster
st.subheader("Çerezler")
st.dataframe(tablo)
# 6) Seçilen durumun isteklerini al ve tablo olarak göster
st.subheader("İstekler")
istekler=tarama["durumlar"][secilen]["istekler"]
st.dataframe(istekler)





