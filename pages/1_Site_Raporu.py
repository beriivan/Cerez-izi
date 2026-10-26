# Çerez İzi - Site Raporu sayfası
# Görevi: bir tarama JSON dosyasını okuyup sitenin adını ve tarihini göstermek.

import json #Json dosyasını okumak
import pandas as pd         # tablo yapmak için
import streamlit as st #web arayüzü için
from pathlib import Path

st.title("Site Raporu")
# data/sonuclar klasöründeki tarama dosyalarını buluyoruz (.json uzantılı olanlar).
dosyalar = sorted(Path("data/sonuclar").glob("*.json"))

# Hiç tarama dosyası yoksa uyarı verip sayfayı burada durduruyoruz.
if not dosyalar:
    st.warning("data/sonuclar klasöründe tarama dosyası yok.")
    st.stop()

# Kenar çubuğunda site seçtiriyoruz. Ekranda dosya adı görünsün (örn. hurriyet.com.tr).
secilen_dosya = st.sidebar.selectbox("Site seç", dosyalar, format_func=lambda d: d.stem)

# Seçilen dosyayı açıp içindekileri "tarama" adlı bir sözlüğe okuyoruz.
with open(secilen_dosya, encoding="utf-8") as dosya:
    tarama = json.load(dosya)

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





