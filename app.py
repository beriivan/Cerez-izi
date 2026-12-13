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
[role="tablist"] { gap: 0.6rem; width: 100%; background: transparent; border: none; padding: 0; box-shadow: none; }
[role="tablist"]::before, [role="tablist"]::after { display: none; }
[data-testid="stTab"] { flex: 1; justify-content: center; height: 2.6rem; border-radius: 999px; background: #111c3d; border: 1px solid rgba(31,182,255,0.35); }
[data-testid="stTab"]:hover { border-color: #1fb6ff; }
[data-testid="stTab"][aria-selected="true"] { background: #1fb6ff; border-color: #1fb6ff; box-shadow: 0 0 16px rgba(31,182,255,0.55); }
[data-testid="stTab"][aria-selected="true"] p { color: #0a1330; font-weight: 700; }
.react-aria-SelectionIndicator { display: none; }
[data-testid="stSidebarHeader"] { height: auto; padding-top: 1rem; }
img[data-testid="stSidebarLogo"] { height: 4.5rem; max-width: 120%; }
</style>
""")
st.navigation(sayfalar).run()

