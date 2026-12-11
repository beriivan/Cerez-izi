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
# Menünün en üstüne yazılı logoyu koyuyoruz.
st.logo("assets/logo_yatay.png", size="large")

# Streamlit logoyu küçük gösteriyor; küçük bir stil koduyla büyütüyoruz.
st.html("""
<style>
[data-testid="stSidebarHeader"] { height: auto; padding-top: 1rem; }
img[data-testid="stSidebarLogo"] { height: 4.5rem; max-width: 120%; }
</style>
""")
st.navigation(sayfalar).run()

