# Çerez İzi - Ana Sayfa
# Görevi: kullanıcıyı karşılamak ve site adresini almak.

import streamlit as st
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent/"cerez_izi"/"olcum"))
from uc_durum import siteyi_uc_durumda_tara

st.title("Web sitelerinin gizlilik izlerini keşfedin.")
st.write("Bir web sitesi seçin,çerez tercihlerini karşılaştırın ve verilerinizin nereye gittiğini öğrenin.")

# Adres kutusu: yazılan adres "adres" değişkenine girer.
adres=st.text_input("Analiz edilecek web sitesi",placeholder="örn.ornek.com")

if st.button("Analiz Başlat", type="primary"):
    if not adres:
        st.warning("Önce bir site adresi yaz.")
    else:
        adres = adres.strip()
        # "ornek.com.tr" yazıldıysa başına https:// ekliyoruz.
        if not adres.startswith("http"):
            adres = "https://" + adres
        # Tarama 1-2 dakika sürer, bu sırada bekleme yazısı dönsün.
        with st.spinner("Taranıyor, 1-2 dakika sürebilir..."):
            dosya_yolu = siteyi_uc_durumda_tara(adres)
        # Rapor sayfası bu siteyi seçili göstersin diye adını hafızaya yazıyoruz.
        st.session_state["son_taranan"] = Path("data/sonuclar") / Path(dosya_yolu).name
        # Tarama bitince rapor sayfasına geçiyoruz.
        st.switch_page("pages/1_Site_Raporu.py")

# Dört kartın resimleri: yazılar resmin içinde.
kart_resimleri = [
    "assets/ikonlar/analiz.png",
    "assets/ikonlar/karsilastirma.png",
    "assets/ikonlar/ulke.png",
    "assets/ikonlar/yapay_zeka.png",
]

# Yan yana 4 sütun açıp her birine bir resim koyuyoruz.
for sutun, resim in zip(st.columns(4), kart_resimleri):
    sutun.image(resim, width="stretch")