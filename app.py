# Çerez İzi - Giriş dosyası
# Görevi: sol menüyü kurmak. Sayfaların içeriği ayrı dosyalarda.
# Çalıştırmak için terminale:  streamlit run app.py


import streamlit as st
st.set_page_config(page_title="Çerez İzi", page_icon="assets/logo.png", layout="wide")

sayfalar=[
    st.Page("ana_sayfa.py",title="Ana Sayfa",icon=":material/home:",default=True),
    st.Page("pages/1_Site_Raporu.py", title="Site Raporu", icon=":material/search:"),
    st.Page("pages/2_Turkiye_Paneli.py", title="Türkiye Paneli", icon=":material/bar_chart:"),
]
# Menünün en üstüne logoyu koyuyoruz.
st.logo("assets/logo.png", size="large")
st.navigation(sayfalar).run()

