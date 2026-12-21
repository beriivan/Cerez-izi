# Çerez İzi - Giriş dosyası
# Görevi: sol menüyü kurmak. Sayfaların içeriği ayrı dosyalarda.
# Çalıştırmak için terminale:  streamlit run app.py


import streamlit as st
st.set_page_config(page_title="Çerez İzi", page_icon="assets/logo.png", layout="wide")
import base64  # resmi yazıya çevirmeye yarayan hazır Python modülü

def resmi_yaziya_cevir(yol):
    # dosyayı oku ("rb" = ikili oku) → base64 yazısına çevir → düz metne dönüştür
    return base64.b64encode(open(yol, "rb").read()).decode()

menu_ikonlari = [  # sıra, menüdeki sayfaların sırasıyla aynı olmalı
    "assets/ikonlar/menu/ev.png",       # 1. Ana Sayfa
    "assets/ikonlar/menu/buyutec.png",  # 2. Site Raporu
    "assets/ikonlar/menu/grafik.png",   # 3. Türkiye Paneli
    "assets/ikonlar/menu/robot.png",  # 4. Yapay Zeka
    "assets/neon-icons/Set1/shield-lock.png",  # 5. Gizlilik Rehberi (kalkan = gizlilik)
    "assets/neon-icons/Set2/badge-award.png",    # 6. Hakkında (ampul = bilgi)

]


css = ""  # boş başlıyoruz, döngüde kuralları ekleyeceğiz
for sira, yol in enumerate(menu_ikonlari, start=1):  # sira: 1, 2, 3...
    css += f"""
[data-testid="stSidebarNav"] li:nth-child({sira}) [data-testid="stIconMaterial"] {{
    color: transparent;  /* Streamlit'in kendi ikonunu görünmez yap */
    background: url("data:image/png;base64,{resmi_yaziya_cevir(yol)}") center / contain no-repeat;  /* yerine bizim resim */
    width: 2.6rem; height: 2.6rem; min-width: 2.6rem;  /* ikon kutusu: hepsi aynı boy → yazılar aynı hizada başlar */
}}"""
css += '[data-testid="stSidebarNav"] a span:has(> [data-testid="stIconMaterial"]) { width: auto; min-width: 1.6rem; }'  # ikonun kutusu da büyüsün
css += '[data-testid="stSidebarNav"] li:nth-child(1) [data-testid="stIconMaterial"] { background-size: 78%; }'  # sadece Ana Sayfa: kutu aynı, içindeki ev resmi %78 (resmin kendisi iri olduğu için)
css += """
[data-testid="stSidebarNavLink"] p { font-size: 1.05rem !important; }  /* menü yazısı biraz büyük */
[data-testid="stSidebarNavLink"] { padding-top: 0.45rem; padding-bottom: 0.45rem; gap: 0.7rem; }  /* satırlar arası ve ikon-yazı arası nefes */
"""
st.html("<style>" + css + "</style>")


sayfalar=[
    st.Page("ana_sayfa.py",title="Ana Sayfa",icon=":material/home:",default=True),
    st.Page("pages/1_Site_Raporu.py", title="Site Raporu", icon=":material/search:"),
    st.Page("pages/2_Turkiye_Paneli.py", title="Türkiye Paneli", icon=":material/bar_chart:"),
    st.Page("pages/3_Yapay_Zeka.py", title="Yapay Zeka", icon=":material/smart_toy:"),
    st.Page("pages/4_Gizlilik_Rehberi.py", title="Gizlilik Rehberi", icon=":material/shield:"),  # yeni sayfa: dosyanın yeri, menüdeki adı, yedek ikon
    st.Page("pages/5_Hakkinda.py", title="Hakkında", icon=":material/info:"),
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
[class*="st-key-kutu_"] { background: rgba(17,28,61,0.75); border: 1px solid rgba(31,182,255,0.35) !important; border-radius: 18px; box-shadow: 0 0 18px rgba(31,182,255,0.18); }  /* adı kutu_ ile başlayan tüm kutular: lacivert zemin, mavi kenar, hafif parıltı */
</style>
""")
dalga=resmi_yaziya_cevir(("assets/dalga.png"))
st.html(f"""
<style>
[data-testid="stMain"]{{
background: linear-gradient(rgba(10,19,48,0.5), rgba(10,19,48,0.38)) fixed,
            url("data:image/png;base64,{dalga}") center bottom/100% auto no-repeat fixed;}}[data-testid="stMainBlockContainer"]{{
    padding-bottom:180px;}}
</style>

""")
st.navigation(sayfalar).run()

