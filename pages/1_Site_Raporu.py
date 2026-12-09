# Çerez İzi - Site Raporu sayfası
# Görevi: bir tarama JSON dosyasını okuyup sitenin adını ve tarihini göstermek.

import json #Json dosyasını okumak
import pandas as pd         # tablo yapmak için
import streamlit as st #web arayüzü için
from pathlib import Path
import geoip2.database


import cerez_izi
from cerez_izi.analiz.takipci import durum_sirketleri, tracker_radar_oku
from cerez_izi.olcum.tarayici import alan_adi_bul
from cerez_izi.analiz.bilgi_turleri import durum_bilgi_sirketleri, BILGI_ADLARI
from cerez_izi.analiz.puanlama import not_hesapla
from cerez_izi.analiz.takipci import durum_sirketleri, tracker_radar_oku, sirket_tablosu,durum_takipcileri
from cerez_izi.analiz.puanlama import not_hesapla, ozet_yaz
from cerez_izi.analiz.bilgi_turleri import durum_bilgi_sirketleri,BILGI_ADLARI,izin_adlari_bul
from cerez_izi.analiz.ulke import  ULKE_DOSYASI,ip_ulkeleri_bul,ulkeleri_say,ulke_adi_bul
import sys

# Satı'nın ölçüm dosyaları birbirini kendi klasöründen çağırıyor.
# O klasörü Python'un arama yoluna ekliyoruz ki bulabilsin.
sys.path.append(str(Path(__file__).resolve().parent.parent / "cerez_izi" / "olcum"))
from uc_durum import siteyi_uc_durumda_tara







st.title("Site Raporu")
# data/sonuclar klasöründeki tarama dosyalarını buluyoruz (.json uzantılı olanlar).


# Tracker Radar listesini (3.357 dosya) her sayfa yenilemesinde tekrar okumamak için
# Streamlit'e "sonucu hatırla" diyoruz. İlk açılışta birkaç saniye sürer, sonra anında gelir.
@st.cache_data
def liste_yukle():
    return tracker_radar_oku()

yeni_adres=st.sidebar.text_input ("Site adresi",placeholder="ornek.com.tr")
tara_dugmesi=st.sidebar.button("Tara")

if tara_dugmesi:
   if not  yeni_adres:
       st.sidebar.warning("Önce bir site adresi yaz.")
   else:
       adres=yeni_adres.strip()
       if not adres.startswith("http"):
           adres="https://"+ adres
       with st.spinner("Taranıyor,1-2 dakika sürebilir..."):
           dosya_yolu=siteyi_uc_durumda_tara(adres)
       st.sidebar.success("Tarama bitti.")
       st.sidebar.write("Dosya:",str(dosya_yolu))
       # Raporda az önce taranan siteyi seçili göster.
       st.session_state["secilen_site"] = Path("data/sonuclar") / Path(dosya_yolu).name

# data/sonuclar klasöründeki tarama dosyalarını buluyoruz (.json uzantılı olanlar).
# Tarama bittikten sonra okuyoruz ki yeni dosya da listede olsun.
dosyalar = sorted(Path("data/sonuclar").glob("*.json"))


# Hiç tarama dosyası yoksa uyarı verip sayfayı burada durduruyoruz.
if not dosyalar:
    st.warning("data/sonuclar klasöründe tarama dosyası yok.")
    st.stop()


# Ana sayfadan yeni bir tarama geldiyse onu seçili göster.
if "son_taranan" in st.session_state:
    st.session_state["secilen_site"] = st.session_state.pop("son_taranan")


# Kenar çubuğunda site seçtiriyoruz. Ekranda dosya adı görünsün (örn. hurriyet.com.tr).
secilen_dosya = st.sidebar.selectbox("Site seç", dosyalar, format_func=lambda d: d.stem, key="secilen_site")

# Seçilen dosyayı açıp içindekileri "tarama" adlı bir sözlüğe okuyoruz.
with open(secilen_dosya, encoding="utf-8") as dosya:
    tarama = json.load(dosya)

# 2) Sitenin adresini ve tarama tarihini ekranda göster
st.header(tarama["url"])
st.caption("Analiz tarihi: " + tarama["tarih"])

# Özet için şirket listesini ve sitenin kendi alan adını hazırlıyoruz.
liste = liste_yukle()
site_alan_adi = alan_adi_bul(tarama["url"])

# Sonraki bölümlerde kullanacağız.
reddet = tarama["durumlar"]["reddet"]

# Her durum için kaç şirket/alan adına istek gittiğini sayıyoruz.
# Durum ölçülemediyse (çerez penceresi bulunamadı) sayı yerine None (yani "yok") yazıyoruz.
sayilar = {}
for durum in ("izin_yok", "reddet", "kabul_et"):
    veri = tarama["durumlar"][durum]
    if veri["basarili"]:
        sayilar[durum] = len(durum_takipcileri(veri["istekler"], site_alan_adi, liste))
    else:
        sayilar[durum] = None


# Kartta gösterilecek yazıyı hazırlayan küçük yardımcı: sayı varsa "87 şirket", yoksa "ölçülemedi".
def sayi_yazisi(sayi):
    if sayi is None:
        return "ölçülemedi"
    return f"{sayi} şirket"


# Hangi bilgi türünü hangi şirketler aldı? Hem not hem de aşağıdaki tablo bunu kullanıyor.
izin_yok_bilgi = durum_bilgi_sirketleri(tarama["durumlar"]["izin_yok"]["istekler"], site_alan_adi, liste)
# Reddet ölçülebildiyse onu da hesaplıyoruz, ölçülemediyse boş sözlük kullanıyoruz.
if reddet["basarili"]:
    reddet_bilgi = durum_bilgi_sirketleri(reddet["istekler"], site_alan_adi, liste)
else:
    reddet_bilgi = {}

# Gizlilik notu: puanlama kurallarına göre harf ve nedenleri hesaplıyoruz.
# "izin_yok" ölçülemediyse sayı None olur; not_hesapla sayı beklediği için 0 veriyoruz.
# set(reddet_bilgi): sözlükten bilgi türlerinin (anahtarların) kümesini yapar.
harf, nedenler = not_hesapla(sayilar["izin_yok"] or 0, sayilar["reddet"], set(reddet_bilgi))
if not tarama["durumlar"]["izin_yok"]["basarili"]:
    harf = "—"
# Notu ve üç durumu yan yana dört büyük kart olarak gösteriyoruz.
not_kart, kart1, kart2, kart3 = st.columns(4)
not_kart.metric("Gizlilik notu", harf)
kart1.metric("Hiçbir şeye tıklamadan", sayi_yazisi(sayilar["izin_yok"]))
kart2.metric("\"Reddet\" dedikten sonra", sayi_yazisi(sayilar["reddet"]))
kart3.metric("\"Kabul et\" dedikten sonra", sayi_yazisi(sayilar["kabul_et"]))

# Sayfayı dört sekmeye bölüyoruz; içlerini sırayla dolduracağız.
sekme_genel, sekme_sirket, sekme_ulke, sekme_cerez = st.tabs(["Genel Bakış", "Şirketler", "Ülkeler", "Çerezler"])

with sekme_genel:

    # Kartların altında sade Türkçe özet.
    st.subheader("Kısaca")
    st.info(ozet_yaz(sayilar["izin_yok"] or 0, sayilar["reddet"], set(reddet_bilgi)))



    # "Reddet" ölçülebildiyse ve hâlâ istek gidiyorsa ana bulguyu kırmızı kutuda gösteriyoruz.
    if sayilar["reddet"] is not None and sayilar["reddet"] > 0:
        st.error(
            f"\"Reddet\" dediniz ama {sayilar['reddet']} takipçi şirkete istek gönderilmeye devam edildi. "

        )
    # Notun nedenlerini açılır bölümde gösteriyoruz.
    with st.expander("Bu not neden verildi?"):
        if not nedenler:
            st.write("Takipçi şirketlere veri gönderildiğine dair bulgu yok.")
        else:
            for neden in nedenler:
                st.write("• " + neden)
    # "Hangi bilgileriniz gönderildi?" tablosu: her bilgi türünü kaç şirket aldı?
    st.subheader("Hangi bilgileriniz gönderildi?")

    satirlar =[]
    for tur ,ad in BILGI_ADLARI.items():
        satir={
            "Bilgi":ad,
            "Hiçbir şeye tıklamadan": f"{len(izin_yok_bilgi.get(tur, set()))} şirket",
        }
        if reddet["basarili"]:
            satir["\"Reddet\" sonrası"] = f"{len(reddet_bilgi.get(tur, set()))} şirket"
        satirlar.append(satir)

    st.dataframe(pd.DataFrame(satirlar), hide_index=True)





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
with sekme_sirket:
    # Şirket tablosu: seçilen durumda veri alan şirketler ve ne iş yaptıkları.
    st.subheader("Verileriniz hangi şirketlere gitti?")
    sirket_satirlari = sirket_tablosu(tarama["durumlar"][secilen]["istekler"], site_alan_adi, liste)

    # Hiç şirket yoksa (ya da durum ölçülemediyse) kısa bir not yazıyoruz.
    if not sirket_satirlari:
        st.write("Bu durumda takipçi şirkete istek gitmedi (ya da bu durum ölçülemedi).")
    else:
        st.write(f"{len(sirket_satirlari)} şirkete istek gitti.")
        sirket_df = pd.DataFrame(sirket_satirlari)
        # Sütun adlarını sade Türkçeye çeviriyoruz.
        sirket_df = sirket_df.rename(columns={
            "sirket": "Şirket",
            "grup": "Ne iş yapıyor?",
            "alan_adi_sayisi": "Kaç adrese bağlandı",
        })
        st.dataframe(sirket_df, hide_index=True)
with sekme_sirket:
    # Tarayıcı izinleri: site konum, bildirim gibi izinler istedi mi?
    st.subheader("Site sizden hangi izinleri istedi?")
    izinler = izin_adlari_bul(tarama["durumlar"][secilen]["izin_istekleri"])

    # Hiç izin istenmediyse bunu da söylüyoruz, bu da iyi bir haber.
    if not izinler:
        st.write("Bu durumda site sizden herhangi bir tarayıcı izni istemedi.")
    else:
        st.write("Site sizden şu izinleri istedi: " + ", ".join(izinler) + ".")
with sekme_ulke:
    # Ülkeler: seçilen durumda istekler hangi ülkelerdeki sunuculara gitti?
    st.subheader("Verileriniz hangi ülkelere gitti?")
    durum_istekleri = tarama["durumlar"][secilen]["istekler"]

    # Ülke veritabanı dosyası bu bilgisayarda yoksa uyarı verip bölümü atlıyoruz.
    if not ULKE_DOSYASI.exists():
        st.write("Ülke veritabanı dosyası bulunamadı (data/listeler klasörüne bakın).")
    else:
        okuyucu = geoip2.database.Reader(ULKE_DOSYASI)
        ip_ulke = ip_ulkeleri_bul(durum_istekleri, okuyucu)
        ulke_sayilari = ulkeleri_say(durum_istekleri, site_alan_adi, ip_ulke)

        if not ulke_sayilari:
            st.write("Bu durumda takipçi sunuculara istek gitmedi (ya da bu durum ölçülemedi).")
        else:
            st.write(f"İstekler {len(ulke_sayilari)} farklı ülkedeki sunuculara gitti.")

            # Her ülke için bir tablo satırı hazırlıyoruz.
            ulke_satirlari = []
            for ulke, sayi in ulke_sayilari.items():
                ulke_satirlari.append({"Ülke": ulke_adi_bul(ulke), "Kaç adrese bağlandı": sayi})

            # En çok adrese bağlanılan ülke en üstte olsun.
            ulke_df = pd.DataFrame(ulke_satirlari).sort_values("Kaç adrese bağlandı", ascending=False)
            st.dataframe(ulke_df, hide_index=True)
            st.caption("Ülke, adresin bağlandığı sunucunun bulunduğu yerdir; şirketin merkezi farklı olabilir. IP Geolocation by DB-IP")








with sekme_cerez:
    # 4) Çerezler: önce sade bir özet cümlesi, sonra sade başlıklı tablo.
    cerezler = tarama["durumlar"][secilen]["cerezler"]
    st.subheader("Çerezler")

    # Hiç çerez yoksa (ya da bu durum ölçülemediyse) kısa bir not yazıp tabloyu atlıyoruz.
    if not cerezler:
        st.write("Bu durumda tarayıcınıza çerez yazılmadı (ya da bu durum ölçülemedi).")
    else:
        tablo = pd.DataFrame(cerezler)

        # Başka şirketlere ait (üçüncü taraf) çerezleri sayıyoruz.
        baska_sayisi = int(tablo["ucuncu_taraf"].sum())
        st.write(f"{len(tablo)} çerezin {baska_sayisi} tanesi ziyaret ettiğiniz siteye değil, başka şirketlere ait.")

        # Başka şirketlere ait çerezler tablonun en üstünde görünsün.
        tablo = tablo.sort_values("ucuncu_taraf", ascending=False)

        # True/False yerine Evet/Hayır yazıyoruz.
        tablo["ucuncu_taraf"] = tablo["ucuncu_taraf"].map({True: "Evet", False: "Hayır"})

        # Sütun adlarını sade Türkçeye çeviriyoruz.
        tablo = tablo.rename(columns={
            "ad": "Çerez adı",
            "alan_adi": "Kimin çerezi",
            "ucuncu_taraf": "Başka bir şirket mi?",
            "sure_gun": "Kaç gün kalır",
        })
        st.dataframe(tablo, hide_index=True)

    # 5) İstek tablosu teknik, sıradan kullanıcı için değil: açılır bölümün içine koyuyoruz.
    with st.expander("Teknik ayrıntılar: sitenin yaptığı bütün istekler"):
        istekler = tarama["durumlar"][secilen]["istekler"]
        st.dataframe(istekler)




