# Çerez İzi - Berivan'ın ilk Streamlit sayfası
# Görevi: data/siteler.csv dosyasını tablo ve grafik olarak göstermek.
# Çalıştırmak için terminale:  streamlit run app.py

import pandas as pd          # tablo verisiyle çalışmak için
import plotly.express as px  # grafik çizmek için
import streamlit as st       # web arayüzü için

# Sayfanın başlığı ve geniş düzen
st.set_page_config(page_title="Çerez İzi", layout="wide")
st.title("Çerez İzi")
st.write("Taranacak sitelerin listesi")

# 1) CSV dosyasını oku. Her satır bir site, sütunlar: url, kategori, tur
siteler = pd.read_csv("data/siteler.csv")

# 2) Kenar çubuğuna bir kategori filtresi koy
kategoriler = ["Tümü"] + sorted(siteler["kategori"].unique().tolist())
secilen = st.sidebar.selectbox("Kategori seç", kategoriler)

# Seçime göre tabloyu filtrele ("Tümü" seçiliyse filtreleme yapma)
if secilen == "Tümü":
    gosterilecek = siteler
else:
    gosterilecek = siteler[siteler["kategori"] == secilen]

# 3) Üstte küçük bir özet: kaç site var
st.metric("Site sayısı", len(gosterilecek))

# 4) Tabloyu göster
st.dataframe(gosterilecek, use_container_width=True)

# 5) Grafik: her kategoride kaç site var, türüne göre renkli
# groupby: aynı kategori ve türdeki satırları gruplayıp sayar
sayimlar = siteler.groupby(["kategori", "tur"]).size().reset_index(name="site_sayisi")

grafik = px.bar(
    sayimlar,
    x="kategori",
    y="site_sayisi",
    color="tur",
    title="Kategoriye göre site sayısı",
    labels={"kategori": "Kategori", "site_sayisi": "Site sayısı", "tur": "Tür"},
)
st.plotly_chart(grafik, use_container_width=True)
