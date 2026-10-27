# Çerez İzi - Site Raporu sayfası
# Görevi: bir tarama JSON dosyasını okuyup sitenin adını ve tarihini göstermek.

import json #Json dosyasını okumak
import pandas as pd         # tablo yapmak için
import streamlit as st #web arayüzü için
from pathlib import Path
from cerez_izi.analiz.takipci import durum_sirketleri, tracker_radar_oku
from cerez_izi.olcum.tarayici import alan_adi_bul

st.title("Site Raporu")
# data/sonuclar klasöründeki tarama dosyalarını buluyoruz (.json uzantılı olanlar).
dosyalar = sorted(Path("data/sonuclar").glob("*.json"))

# Tracker Radar listesini (3.357 dosya) her sayfa yenilemesinde tekrar okumamak için
# Streamlit'e "sonucu hatırla" diyoruz. İlk açılışta birkaç saniye sürer, sonra anında gelir.
@st.cache_data
def liste_yukle():
    return tracker_radar_oku()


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

# Özet cümlesi için şirket listesini ve sitenin kendi alan adını hazırlıyoruz.
liste = liste_yukle()
site_alan_adi = alan_adi_bul(tarama["url"])

# Hiçbir şeye tıklamadan kaç şirket/alan adına istek gitti?
izin_yok_sayisi = len(durum_sirketleri(tarama["durumlar"]["izin_yok"]["istekler"], site_alan_adi, liste))

# "Reddet" durumu ölçülebildiyse ayrıca sayıyoruz.
reddet = tarama["durumlar"]["reddet"]
if reddet["basarili"]:
    reddet_sayisi = len(durum_sirketleri(reddet["istekler"], site_alan_adi, liste))
    st.info(
        f"Siz hiçbir şeye tıklamadan {izin_yok_sayisi} şirket ve alan adıyla bağlantı kuruldu. "
        f"\"Reddet\" dediğinizde bile {reddet_sayisi} tanesine istek gönderilmeye devam etti."
    )
else:
    st.info(
        f"Siz hiçbir şeye tıklamadan {izin_yok_sayisi} şirket ve alan adıyla bağlantı kuruldu. "
        "\"Reddet\" durumu ölçülemedi (çerez penceresi bulunamadı)."
    )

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





