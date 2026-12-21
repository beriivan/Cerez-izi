# Çerez İzi - Site Raporu sayfası
# Görevi: bir tarama JSON dosyasını okuyup sitenin adını ve tarihini göstermek.

import json #Json dosyasını okumak
import pandas as pd         # tablo yapmak için
import streamlit as st #web arayüzü için
from pathlib import Path
import geoip2.database
import plotly.graph_objects as go


import cerez_izi
from cerez_izi.analiz.takipci import durum_sirketleri, tracker_radar_oku
from cerez_izi.olcum.tarayici import alan_adi_bul
from cerez_izi.analiz.bilgi_turleri import durum_bilgi_sirketleri, BILGI_ADLARI
from cerez_izi.analiz.puanlama import not_hesapla
from cerez_izi.analiz.takipci import durum_sirketleri, tracker_radar_oku, sirket_tablosu,durum_takipcileri
from cerez_izi.analiz.puanlama import not_hesapla, ozet_yaz
from cerez_izi.analiz.bilgi_turleri import durum_bilgi_sirketleri,BILGI_ADLARI,izin_adlari_bul
from cerez_izi.analiz.ulke import  ULKE_DOSYASI,ip_ulkeleri_bul,ulkeleri_say,ulke_adi_bul
from cerez_izi.analiz.takipci import taraf_sayilari








# data/sonuclar klasöründeki tarama dosyalarını buluyoruz (.json uzantılı olanlar).


# Tracker Radar listesini (3.357 dosya) her sayfa yenilemesinde tekrar okumamak için
# Streamlit'e "sonucu hatırla" diyoruz. İlk açılışta birkaç saniye sürer, sonra anında gelir.
@st.cache_data
def liste_yukle():
    return tracker_radar_oku()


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


# Üstte iki seçim kutusu yan yana: hangi site, hangi durum.
secim1, secim2 = st.columns(2)
secilen_dosya = secim1.selectbox("Site seç", dosyalar, format_func=lambda d: d.stem, key="secilen_site")


# 3) Hangi durumu göstereceğimizi kullanıcıya seçtir
durum_adlari ={
    "izin_yok":"İzin yok",
    "reddet":"Reddet",
    "kabul_et":"Kabul et",}

secilen= secim2.selectbox(
    "Durum Seç",
    list(durum_adlari.keys()),
#seçenekler: izin_yok, reddet, kabul_et
    format_func=lambda x:durum_adlari[x],)



# Seçilen dosyayı açıp içindekileri "tarama" adlı bir sözlüğe okuyoruz.
with open(secilen_dosya, encoding="utf-8") as dosya:
    tarama = json.load(dosya)

# Başlıkta sitenin adı, altında tarih ve adres.
st.title(f"{secilen_dosya.stem} – Gizlilik Raporu")
st.caption(f"Analiz tarihi: {tarama['tarih'][:10]}  •  Site: {secilen_dosya.stem}")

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



secilen_veri=tarama["durumlar"][secilen]
#secilen durumda istekler kaç farklı ülkeye gitti?Ülke yoksa"-"yazıyoruz.
ulke_sayisi="-"
if secilen_veri["basarili"] and ULKE_DOSYASI.exists():
    okuyucu=geoip2.database.Reader(ULKE_DOSYASI)
    ip_ulke=ip_ulkeleri_bul(secilen_veri["istekler"],okuyucu)
    ulke_sayisi=len(ulkeleri_say(secilen_veri["istekler"],site_alan_adi,ip_ulke))

if secilen_veri["basarili"]:
    sirket_sayisi=sayilar[secilen]
    cerez_sayisi=len(secilen_veri["cerezler"])
else:
    sirket_sayisi="-"
    cerez_sayisi="-"

# Üstteki dört kart: solda ikon, sağda sayı.
kartlar = [
    ("kart_not", "Gizlilik notu", harf),
    ("kart_sirket", "Takipçi şirket", sirket_sayisi),
    ("kart_ulke", "Ülke sayısı", ulke_sayisi),
    ("kart_cerez", "Çerez sayısı", cerez_sayisi),
]
for sutun, (ikon, baslik, deger) in zip(st.columns(4), kartlar):
    with sutun.container(border=True):
        ikon_yeri, sayi_yeri = st.columns([1, 2], vertical_alignment="center")
        ikon_yeri.image(f"assets/ikonlar/{ikon}.png", width="stretch")
        sayi_yeri.metric(baslik, deger)


# Sekmelerin görünümü (yuvarlak, seçili olan turkuaz) app.py'deki stilde.
# Sayfayı dört sekmeye bölüyoruz; içlerini sırayla dolduracağız.
sekme_genel, sekme_sirket, sekme_ulke, sekme_cerez,sekme_karsi = st.tabs(["Genel Bakış", "Şirketler", "Ülkeler", "Çerezler","Karşılaştırma"])


with sekme_karsi:
    kart1, kart2, kart3 = st.columns(3)
    kart1.metric("Hiçbir şeye tıklamadan", sayi_yazisi(sayilar["izin_yok"]))
    kart2.metric("\"Reddet\" dedikten sonra", sayi_yazisi(sayilar["reddet"]))
    kart3.metric("\"Kabul et\" dedikten sonra", sayi_yazisi(sayilar["kabul_et"]))

with sekme_genel:
                    # Her durum için birinci ve üçüncü taraf istek sayılarını topluyoruz.
                    adlar = ["Başlangıç", "Reddet", "Kabul"]
                    birinci_liste = []
                    ucuncu_liste = []
                    for durum in ("izin_yok", "reddet", "kabul_et"):
                        veri = tarama["durumlar"][durum]
                        if veri["basarili"]:
                            birinci, ucuncu = taraf_sayilari(veri["istekler"], site_alan_adi)
                        else:
                            birinci, ucuncu = None, None  # ölçülemeyen durumda sütun çizilmez
                        birinci_liste.append(birinci)
                        ucuncu_liste.append(ucuncu)

                    # Yan yana iki sütun grubu: turkuaz birinci taraf, mor üçüncü taraf.

                    # Senaryolara göre veri aktarımı
                    grafik = go.Figure()  # boş bir grafik aç
                    grafik.add_trace(go.Bar(  # 1. seri: birinci taraf (sitenin kendisi)
                        name="Birinci Taraf",  # lejantta görünen ad
                        x=adlar, y=birinci_liste,  # x: durum adları, y: istek sayıları
                        marker_color="#22D3F5",  # camgöbeği renk
                        text=birinci_liste, textposition="outside",  # sayıyı çubuğun üstüne yaz
                        textfont=dict(color="white", size=13),  # o sayı beyaz olsun
                        cliponaxis=False,  # sayı grafik alanından taşarsa kesilmesin
                        hovertemplate="<b>%{x}</b><br>Birinci taraf: %{y} istek<extra></extra>",  # fareyle üstüne gelince çıkan yazı
                    ))
                    grafik.add_trace(go.Bar(  # 2. seri: üçüncü taraf (başka şirketler)
                        name="Üçüncü Taraf",
                        x=adlar, y=ucuncu_liste,
                        marker_color="#8B4DFF",  # mor renk
                        text=ucuncu_liste, textposition="outside",
                        textfont=dict(color="white", size=13),
                        cliponaxis=False,
                        hovertemplate="<b>%{x}</b><br>Üçüncü taraf: %{y} istek<extra></extra>",
                    ))
                    grafik.update_layout(  # grafiğin genel görünüm ayarları
                        barmode="group",  # iki seri üst üste değil yan yana dursun
                        barcornerradius=6,  # çubukların köşeleri 6 piksel yuvarlak
                        bargap=0.35,  # gruplar arasındaki boşluk
                        bargroupgap=0.1,  # aynı gruptaki iki çubuk arasındaki boşluk
                        height=320,  # grafik yüksekliği (piksel)
                        paper_bgcolor="rgba(0,0,0,0)",  # dış zemin şeffaf: kartın rengi görünsün
                        plot_bgcolor="rgba(6,15,46,0.6)",  # çizim alanının arkasında hafif koyu dikdörtgen
                        font=dict(color="white", family="Inter, Poppins, sans-serif"),  # yazı tipi ve rengi
                        margin=dict(l=10, r=10, t=40, b=10),  # kenar boşlukları
                        legend=dict(orientation="h", x=1, xanchor="right", y=1.18),  # lejant yatay, sağ üstte
                        xaxis=dict(showgrid=False, title=None,
                                   tickfont=dict(size=13, color="white", weight="bold")),  # alttaki grup adları kalın
                        yaxis=dict(showgrid=False, zeroline=False, nticks=5, color="#94a3b8"),  # ızgarasız, veriye göre ~5 sayı
                    )



                    grafik_sol,grafik_sag=st.columns([3,2])

                    with grafik_sol.container(border=True,height="stretch",key="kutu_senaryo"):
                        st.subheader("Senaryolara Göre Veri Aktarımı")
                        st.plotly_chart(grafik,config={"displayModeBar":False})
                        st.caption("İstek sayıları.Ölçülemeyen durumda sütun görünemez.")

                    with grafik_sag.container(border=True,height="stretch",key="kutu_halka"):
                        st.subheader("Şirketler ne yapıyor?")
                        gruplar={}
                        for satir in sirket_tablosu(secilen_veri["istekler"],site_alan_adi,liste):
                            gruplar[satir["grup"]]=gruplar.get(satir["grup"],0)+1
                        if not gruplar:
                            st.write("Bu Durumda Gösterilecek Şirket Yok.")
                        else :
                            halka=go.Figure()  # boş bir grafik aç
                            halka.add_pie(  # halka (donut) grafik
                                labels=list(gruplar.keys()),  # dilim adları: Reklam, İstatistik...
                                values=list(gruplar.values()),  # her gruptaki şirket sayısı
                                hole=0.65,  # ortası boş: %65'i delik, kalın halka olur
                                textinfo="none",  # dilimlerin üstüne yazı yazma
                                sort=False,  # dilimleri büyüklüğe göre yeniden sıralama
                                marker=dict(
                                    colors=["#1E90FF", "#22C8F5", "#2ECC9A", "#F5A25D", "#6A3DF0"],  # beş renk
                                    line=dict(color="#0B1A45", width=3),  # dilim aralarında kart renginde ince ayraç
                                ),
                                hovertemplate="%{label}: %{value} şirket<extra></extra>",  # fareyle üstüne gelince çıkan yazı
                            )
                            halka.update_layout(
                                height=320,
                                paper_bgcolor="rgba(0,0,0,0)",  # şeffaf zemin
                                font=dict(color="white", family="Inter, Poppins, sans-serif"),
                                margin=dict(l=10, r=10, t=10, b=10),
                                legend=dict(orientation="v", x=1, y=0.5, yanchor="middle"),  # lejant sağda, dikey
                                annotations=[dict(text=f"<b>Not</b><br><b>{harf}</b>",  # ortada iki satır yazı
                                                  showarrow=False, font=dict(size=30, color="white"))],
                            )
                            st.plotly_chart(halka,config={"displayModeBar":False})

                    # Görseldeki gibi: solda ampul ikonu, sağda başlık ve özet cümlesi.
                    with st.container(border=True, key="kutu_ozet"):
                        ikon, yazi = st.columns([1, 15], vertical_alignment="center")
                        ikon.markdown("## :material/lightbulb:")
                        yazi.markdown("**Özet Analiz**")
                        yazi.caption(ozet_yaz(sayilar["izin_yok"] or 0, sayilar["reddet"], set(reddet_bilgi)))

with sekme_genel:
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

with sekme_karsi:
    # Üç durumdaki takipçi şirket sayısı: grafikte yan yana göstereceğiz.
    grafik_verisi = pd.DataFrame({
        "Durum": ["Hiçbir şeye tıklamadan", "Reddet", "Kabul et"],
        "Takipçi şirket": [
            sayilar["izin_yok"] or 0,
            sayilar["reddet"] or 0,
            sayilar["kabul_et"] or 0,
        ],
    })
    st.subheader("Seçimine göre veri aktarımı")
    st.bar_chart(grafik_verisi, x="Durum", y="Takipçi şirket")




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




