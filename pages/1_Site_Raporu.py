# Çerez İzi - Site Raporu sayfası
# Görevi: bir tarama JSON dosyasını okuyup sitenin adını ve tarihini göstermek.

import base64
import json #Json dosyasını okumak
import pandas as pd         # tablo yapmak için
import streamlit as st #web arayüzü için
from pathlib import Path
import geoip2.database
import plotly.graph_objects as go
from cerez_izi.analiz.panel import tum_siteler_ozeti, kategorileri_oku, az_istekleri_isaretle, olcum_uyarisi
from cerez_izi.analiz.cerez import cerez_satirlari, sure_yazisi, cerez_turu_sayilari, CEREZ_TURLERI
from cerez_izi.analiz.ulke import ULKE_DOSYASI, ip_ulkeleri_bul, ulkeleri_say, ulke_adi_bul, ulke_yuzdeleri, ULKE_KONUMLARI
from cerez_izi.analiz.bilgi_turleri import durum_bilgi_sirketleri, BILGI_ADLARI, izin_adlari_bul, sirket_bilgi_sayilari
from cerez_izi.analiz.puanlama import not_hesapla, ozet_yaz, karsilastirma_yazisi
from cerez_izi.analiz.takipci import (tracker_radar_oku, sirket_tablosu, durum_sirketleri, durum_takipcileri,
                                      taraf_sayilari, logo_dosya_adi)
from cerez_izi.analiz.tcf import tcf_ozeti
from cerez_izi.olcum.tarayici import alan_adi_bul


# Tracker Radar listesini (3.357 dosya) her sayfa yenilemesinde tekrar okumamak için
# Streamlit'e "sonucu hatırla" diyoruz. İlk açılışta birkaç saniye sürer, sonra anında gelir.
@st.cache_data
def liste_yukle():
    return tracker_radar_oku()

@st.cache_data
def not_dagilimi_yukle():
    # Yalnızca siteler.csv'deki siteler sayılsın (Türkiye Paneli ile aynı sayılar çıksın)
    ozetler =tum_siteler_ozeti("data/sonuclar",liste_yukle(),kategorileri_oku("data/siteler.csv"))
    notlar = [o["not"] for o in ozetler if o["not"] in ("A","B","C","D","E")]
    dagilim = {h: notlar.count(h) for h in  ("A","B","C","D","E")}
    return dagilim, len(notlar)



# data/sonuclar klasöründeki tarama dosyalarını buluyoruz (.json uzantılı olanlar).
# Tarama bittikten sonra okuyoruz ki yeni dosya da listede olsun.
dosyalar = sorted(Path("data/sonuclar").glob("*.json"))


# Hiç tarama dosyası yoksa uyarı verip sayfayı burada durduruyoruz.
if not dosyalar:
    st.warning("data/sonuclar klasöründe tarama dosyası yok.")
    st.stop()


# Ana sayfada yeni bir tarama yapıldıysa onu "rapordaki site" olarak hatırla.
# (session_state: sayfalar arasında taşınan küçük hafıza)
if "son_taranan" in st.session_state:
    st.session_state["rapor_sitesi"] = st.session_state.pop("son_taranan")

# Hangi siteyi gösterelim? Ana sayfadan gelen site; yoksa en son taranan dosya.
secilen_dosya = st.session_state.get("rapor_sitesi")
if secilen_dosya is None or not Path(secilen_dosya).exists():
    secilen_dosya = max(dosyalar, key=lambda d: d.stat().st_mtime)  # st_mtime: dosyanın son değişme zamanı
secilen_dosya = Path(secilen_dosya)



# Seçilen dosyayı açıp içindekileri "tarama" adlı bir sözlüğe okuyoruz.
with open(secilen_dosya, encoding="utf-8") as dosya:
    tarama = json.load(dosya)
# Neredeyse hiç yüklenmeyen durumları "ölçülemedi" sayıyoruz (site taramayı engellemiş olabilir).
tarama = az_istekleri_isaretle(tarama)

# Tarihi "2026-12-06" yerine "06 Aralık 2026" diye yazmak için ay adları
AY_ADLARI = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran",
             "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
yil, ay, gun = tarama["tarih"][:10].split("-")  # "2026-12-06" → "2026", "12", "06"
tarih_yazisi = f"{gun} {AY_ADLARI[int(ay) - 1]} {yil}"  # ay 12 → listenin 11. elemanı (sayma 0'dan başlar)

# Başlıktaki kısa ad: "a101.com.tr" → "A101"
kisa_ad = secilen_dosya.stem.split(".")[0].capitalize()

# Tasarımdaki başlık: üstte küçük "← Site Raporu" bağlantısı (Ana Sayfa'ya döner), altında başlık ve tarih
# Başlık solda, durum seçimi sağda küçük bir kutuda (alt alta üç seçenek)
baslik_yeri, durum_yeri = st.columns([3, 1], vertical_alignment="center")

with baslik_yeri:
    # "← Site Raporu": Ana Sayfa'ya dönen turkuaz bağlantı. href="/" = uygulamanın ilk sayfası.
    # (st.page_link yerine düz bağlantı: sunucu yeni açılmışken de hata vermiyor)
    st.markdown('<a href="/" target="_self" style="color:#22D3F5; text-decoration:none;">← Site Raporu</a>',
                unsafe_allow_html=True)
    # Başlık: site adı beyaz, vurgulu kısım Ana Sayfa'daki mavi. clamp: yazı ekrana göre büyür küçülür
    st.markdown(
        f"""<div style="font-size:clamp(2rem, 3.4vw, 3.1rem); font-weight:800; color:white; line-height:1.15;">{kisa_ad}<br>
        <span style="color:#1fb6ff;">verilerinizi kimlere</span> gönderiyor?</div>
        <div style="color:#b6c4de; font-size:1.05rem; margin-top:10px;">Çerez seçiminize göre hangi şirketlere ve ülkelere istek gittiğini inceleyin.</div>""",
        unsafe_allow_html=True,
    )
    st.caption(f"Analiz Tarihi: {tarih_yazisi}  •  Site: {secilen_dosya.stem}")

durum_adlari = {
    "izin_yok": "Hiçbir şey yapmadan",
    "reddet": "Reddet",
    "kabul_et": "Kabul et",
}
def durum_etiketi(d):
    # Ölçülemeyen durumun yanına "(ölçülemedi)" yazıyoruz ki kullanıcı tıklamadan önce bilsin.
    if tarama["durumlar"][d]["basarili"]:
        return durum_adlari[d]
    return f"{durum_adlari[d]} (ölçülemedi)"

with durum_yeri.container(border=True, key="kutu_durum"):
    secilen = st.radio(
        "Durum",
        options=["kabul_et", "reddet", "izin_yok"],  # ekranda sıra: Kabul et, Reddet, Hiçbir şey yapmadan
        # Açılışta "Kabul et" seçili olsun; ölçülemediyse "Hiçbir şey yapmadan" seçilir
        index=0 if tarama["durumlar"]["kabul_et"]["basarili"] else 2,
        format_func=durum_etiketi,  # ekranda Türkçe adlar (+ ölçülemediyse not)
        label_visibility="collapsed",  # "Durum" başlığını gizle
        key="secilen_durum",
    )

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

# Seçilen durum ölçülemediyse kartların üstünde açık bir uyarı gösteriyoruz.
# Yoksa "-" ve "istek gitmedi" yazıları "bu site temiz" diye yanlış anlaşılabilir.
if not secilen_veri["basarili"]:
    st.warning(olcum_uyarisi(tarama, secilen, durum_adlari[secilen]), icon=":material/info:")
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
# key'in sonundaki sayı değişince sekmeler baştan kurulur ve ilk sekme (Genel Bakış) açılır.
# Karşılaştırma'daki "Detayları Gör" düğmesi bu sayıyı artırarak Genel Bakış'a dönüyor.
sekme_genel, sekme_sirket, sekme_ulke, sekme_cerez, sekme_karsi = st.tabs(
    ["Genel Bakış", "Şirketler", "Ülkeler", "Çerezler", "Karşılaştırma"],
    key=f"sekmeler_{st.session_state.get('sekme_no', 0)}")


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
                        st.caption("İstek sayıları. Ölçülemeyen durumda sütun görünmez.")

                    # Bu kutuya özel görünüm: beyaz çerçeve + halkaya mavi neon parlama
                    st.markdown(
                        """<style>
                        div.st-key-kutu_halka.st-key-kutu_halka { border: 1.5px solid rgba(255,255,255,0.75) !important; }  /* çerçeve beyaz; seçiciyi uzattık ki app.py'deki mavi kenarı yensin */
                        .st-key-kutu_halka .pielayer { filter: drop-shadow(0 0 12px rgba(0,145,255,0.7)); }  /* halka parlasın */
                        </style>""",
                        unsafe_allow_html=True,
                    )

                    with grafik_sag.container(border=True, height="stretch", key="kutu_halka"):
                        st.subheader("Gizlilik Notu Dağılımı")

                        dagilim, toplam = not_dagilimi_yukle()  # taranan tüm sitelerin notları: {"A": 25, ..., "E": 68}
                        harfler = ["A", "B", "C", "D", "E"]

                        # Halka dilimi ile listedeki nokta aynı renkte olmalı, yoksa hangi dilim hangi not anlaşılmaz
                        not_renkleri = ["#00D2FF", "#4F5BFF", "#00E5C3", "#F59E0B", "#D946EF"]

                        if toplam == 0:
                            st.info("Henüz not verilmiş site yok.")
                        else:
                            yuzdeler = [round(dagilim[h] / toplam * 100) for h in harfler]

                            halka = go.Figure()
                            halka.add_trace(go.Pie(
                                labels=harfler,
                                values=[dagilim[h] for h in harfler],
                                hole=0.72,  # ince halka
                                sort=False,
                                direction="clockwise",
                                rotation=0,  # saat 12'den başla
                                textinfo="none",
                                marker=dict(colors=not_renkleri, line=dict(color="#021233", width=2)),
                                hovertemplate="<b>%{label} notu</b><br>%{value} site<extra></extra>",
                            ))

                            # Ortada: bu sitenin notu ve o notu alan sitelerin oranı (ör. %73 / E)
                            if harf in harfler:
                                orta_yuzde = f"%{yuzdeler[harfler.index(harf)]}"
                            else:  # site ölçülemediyse
                                orta_yuzde = "—"
                            halka.update_layout(
                                height=230,
                                showlegend=False,  # lejantı sağa kendimiz yazıyoruz
                                paper_bgcolor="rgba(0,0,0,0)",
                                margin=dict(l=0, r=0, t=5, b=5),
                                annotations=[
                                    dict(text=f"<b>{orta_yuzde}</b>", x=0.5, y=0.58, showarrow=False, font=dict(size=34, color="white")),
                                    dict(text=f"<b>{harf}</b>", x=0.5, y=0.38, showarrow=False, font=dict(size=26, color="white")),
                                ],
                            )

                            halka_yeri, lejant_yeri = st.columns([3, 2], vertical_alignment="center")
                            halka_yeri.plotly_chart(halka, config={"displayModeBar": False}, width="stretch")

                            # Sağdaki liste: parlayan renkli nokta + "A (%27)"
                            for h, renk, yuzde in zip(harfler, not_renkleri, yuzdeler):
                                lejant_yeri.markdown(
                                    f"""
                                    <div style="display:flex; align-items:center; gap:10px; margin:10px 0; color:#E2E8F0; font-size:15px;">
                                        <span style="width:13px; height:13px; border-radius:50%; background:{renk}; box-shadow:0 0 8px {renk}; display:inline-block;"></span>
                                        {h} (%{yuzde})
                                    </div>
                                    """,
                                    unsafe_allow_html=True,
                                )

                        st.caption(f"Taranan {toplam} sitenin notları. Ortada bu sitenin notu ve aynı notu alan sitelerin oranı.")


                    # Görseldeki gibi: solda ampul ikonu, sağda başlık ve özet cümlesi.
                    with st.container(border=True, key="kutu_ozet"):
                        ikon, yazi = st.columns([1, 15], vertical_alignment="center")
                        ikon.markdown("## :material/lightbulb:")
                        yazi.markdown("**Özet Analiz**")
                        yazi.caption(ozet_yaz(sayilar["izin_yok"], sayilar["reddet"], set(reddet_bilgi)))

with sekme_genel:
    # "Reddet" ölçülebildiyse ve hâlâ istek gidiyorsa ana bulguyu kırmızı kutuda gösteriyoruz.
    if sayilar["reddet"] is not None and sayilar["reddet"] > 0:
        st.error(
            f"\"Reddet\" dediniz ama {sayilar['reddet']} takipçi şirkete istek gönderilmeye devam edildi."
        )
    # Notun nedenlerini açılır bölümde gösteriyoruz.
    with st.expander("Bu not neden verildi?"):
        if harf == "—":
            st.write("Bu site ölçülemediği için not verilmedi.")
        elif not nedenler:
            st.write("Takipçi şirketlere veri gönderildiğine dair bulgu yok.")
        else:
            for neden in nedenler:
                st.write("• " + neden)
    # ---------- "Hangi bilgileriniz gönderildi?" (ölçülen) ----------
    # Açılıp kapanan satır (expander): sonuç başlıkta hep görünür, ayrıntı tıklayınca açılır.
    kabul_et = tarama["durumlar"]["kabul_et"]
    kabul_bilgi = durum_bilgi_sirketleri(kabul_et["istekler"], site_alan_adi, liste)
    sutunlar = [("izin_yok", "Hiçbir şeye tıklamadan", izin_yok_bilgi), ("reddet", "\"Reddet\" sonrası", reddet_bilgi),
                ("kabul_et", "\"Kabul et\" sonrası", kabul_bilgi)]
    # Yalnızca ölçülen durumlar sütun olur; ölçülemeyenleri altta bir cümleyle söylüyoruz.
    olculenler = [s for s in sutunlar if tarama["durumlar"][s[0]]["basarili"]]
    olculemeyenler = [s[1] for s in sutunlar if not tarama["durumlar"][s[0]]["basarili"]]

    satirlar = []
    for tur, ad in BILGI_ADLARI.items():
        sayilar_satiri = [len(bilgiler.get(tur, set())) for durum, baslik, bilgiler in olculenler]
        if sum(sayilar_satiri) > 0:  # hiçbir şirkete gitmeyen bilgi türünü tabloya koymuyoruz
            satir = {"Bilgi": ad}
            for (durum, baslik, bilgiler), sayi in zip(olculenler, sayilar_satiri):
                satir[baslik] = f"{sayi} şirket"
            satirlar.append(satir)

    if not olculenler:
        bilgi_sonucu = "ölçülemedi"
    elif satirlar:
        bilgi_sonucu = ", ".join(satir["Bilgi"] for satir in satirlar)  # bulunan bilgi türlerinin adları
    else:
        bilgi_sonucu = "bir bulguya rastlanmadı"

    with st.expander(f"Hangi bilgileriniz gönderildi? — :blue[{bilgi_sonucu}]"):
        if not olculenler:
            st.write("Bu site ölçülemediği için hangi bilgilerin gönderildiğini bilmiyoruz.")
        else:
            if satirlar:
                st.dataframe(pd.DataFrame(satirlar), hide_index=True)
            else:
                st.write("Baktığımız bilgi türlerinden hiçbirine rastlanmadı.")
            notlar = []  # alttaki açıklamalar tek paragrafta toplanıyor
            if olculemeyenler:
                notlar.append("Ölçülemeyen durumlar: " + ", ".join(olculemeyenler) + ".")
            notlar.append("IP adresiniz (yaklaşık konumunuz) her istekte kendiliğinden gider. Sayılar, adından anlaşılan "
                          "parametrelere dayanır; gerçek sayı daha yüksek olabilir.")
            st.caption(" ".join(notlar))

    # ---------- "Neye izin verdiniz?" (beyan edilen) ve tarayıcı izinleri ----------
    izin_yazisi, amaclar, ozellikler = tcf_ozeti(kabul_et)
    secilen_durum = tarama["durumlar"][secilen]
    izinler = izin_adlari_bul(secilen_durum["izin_istekleri"])

    if amaclar or ozellikler:
        izin_sonucu = f"{len(amaclar)} amaç, {kabul_et['tcf']['sirket_sayisi']} şirket"
    elif not kabul_et["basarili"]:
        izin_sonucu = "ölçülemedi"
    else:
        izin_sonucu = "izin kaydı bulunamadı"
    if izinler:  # site konum gibi bir izin istediyse bu da başlıkta görünsün
        izin_sonucu += " • tarayıcı izni istedi: " + ", ".join(izinler)

    with st.expander(f"Neye izin verdiniz? — :blue[{izin_sonucu}]"):
        st.write(izin_yazisi)
        for amac in amaclar:
            st.markdown(f":blue[:material/check_circle:] {amac}")
        for ozellik in ozellikler:  # özel özellikler daha hassas: turuncu uyarı işareti
            st.markdown(f":orange[:material/error:] {ozellik}")
        if amaclar or ozellikler:  # beyan edilen ile ölçülenin karşılaştırması
            olculen = len(durum_sirketleri(kabul_et["istekler"], site_alan_adi, liste))
            st.caption(f"Bu, sitenin beyan ettiği izindir. Ölçümümüzde \"Kabul et\" sonrası {olculen} şirkete istek gitti.")
        if izinler:
            st.write("**Tarayıcı izinleri:** Site sizden şunları istedi: " + ", ".join(izinler) + ".")
        elif secilen_durum["basarili"]:
            st.write("**Tarayıcı izinleri:** Seçtiğiniz durumda site konum, bildirim, kamera veya mikrofon izni istemedi.")
        else:
            st.write("**Tarayıcı izinleri:** Seçtiğiniz durum ölçülemedi.")

with sekme_sirket:
    # Şirketler: solda aranabilir şirket listesi, sağda seçilen şirketin detay kartı.
    sirket_satirlari = sirket_tablosu(tarama["durumlar"][secilen]["istekler"], site_alan_adi, liste)
    # Listede en çok istek giden şirket en üstte olsun
    sirket_satirlari.sort(key=lambda s: -s["istek_sayisi"])

    # Hiç şirket yoksa aynı tasarımda bir kart içinde nedenini yazıyoruz.
    if not sirket_satirlari:
        with st.container(border=True, key="kutu_sirket_bos"):
            st.subheader("Tespit Edilen Şirketler")
            if tarama["durumlar"][secilen]["basarili"]:
                st.write("Bu durumda başka hiçbir şirkete istek gitmedi. "
                         "Sağ üstten başka bir durum seçip karşılaştırabilirsiniz.")
            else:
                st.write("Bu durum ölçülemedi, bu yüzden hangi şirketlere istek gittiğini bilmiyoruz.")
    else:
        # Her grup için kısa, genel bir açıklama (şirkete özel bilgi uydurmuyoruz)
        GRUP_ACIKLAMALARI = {
            "Reklam": "Reklam gösterme ve reklam hedefleme hizmetleri sunar.",
            "İstatistik": "Ziyaretçi istatistikleri ve ölçüm hizmetleri sunar.",
            "Sosyal medya": "Sosyal medya hizmetleri ve paylaşım düğmeleri sunar.",
            "Giriş ve ödeme": "Giriş yapma ve ödeme hizmetleri sunar.",
            "Sayfanın çalışması için": "Sayfanın çalışması için dosya, yazı tipi gibi hizmetler sunar.",
            "Diğer": "Takipçi listelerinde 'diğer' hizmetler arasında geçiyor.",
            "Bilinmiyor": "Takipçi listelerinde yer almıyor; ne iş yaptığı bilinmiyor.",
        }
        LOGO_KLASORU = Path("assets/logolar")

        def logo_goster(yer, sirket, boy):
            # Logo dosyası varsa onu, yoksa baş harfli neon yuvarlak gösterir.
            dosya = LOGO_KLASORU / logo_dosya_adi(sirket)
            if dosya.exists():
                yer.image(str(dosya), width=boy)
            else:
                yer.markdown(
                    f'<div style="width:{boy}px; height:{boy}px; border-radius:50%; '
                    f'background:linear-gradient(135deg,#1E90FF,#8B4DFF); color:white; font-weight:700; '
                    f'font-size:{boy // 2}px; display:flex; align-items:center; justify-content:center; '
                    f'box-shadow:0 0 10px rgba(31,182,255,0.5);">{sirket[0].upper()}</div>',
                    unsafe_allow_html=True,
                )

        def sirket_sec(ad):
            # Listedeki düğmeye tıklanınca seçilen şirketi hafızaya yazar.
            st.session_state["secili_sirket"] = ad

        liste_yeri, detay_yeri = st.columns([1, 1])

        # ---------- SOL KART: şirket listesi ----------
        with liste_yeri.container(border=True, key="kutu_sirket_liste"):
            st.subheader("Tespit Edilen Şirketler")
            aranan = st.text_input("Şirket ara", placeholder="Şirket ara…", icon=":material/search:",
                                   label_visibility="collapsed", key="sirket_ara")
            # Aranan yazı şirket adında geçiyorsa listede kalsın (büyük/küçük harf fark etmez)
            gorunenler = [s for s in sirket_satirlari if aranan.lower() in s["sirket"].lower()]

            # Seçili şirket: hafızadaki; listede yoksa ilk şirket
            adlar = [s["sirket"] for s in sirket_satirlari]
            if st.session_state.get("secili_sirket") not in adlar:
                st.session_state["secili_sirket"] = adlar[0]
            secili = next(s for s in sirket_satirlari if s["sirket"] == st.session_state["secili_sirket"])

            if not gorunenler:
                st.caption("Bu adla bir şirket bulunamadı.")
            with st.container(height=420, border=False):  # liste uzunsa kutu içinde kaydırılsın
                for i, s in enumerate(gorunenler):
                    logo_yeri, ad_yeri, dugme_yeri = st.columns([1, 4, 2], vertical_alignment="center")
                    logo_goster(logo_yeri, s["sirket"], 36)
                    ad_yeri.markdown(f"**{s['sirket']}**  \n<span style='color:#9CA3AF; font-size:0.85rem'>{s['grup']}</span>",
                                     unsafe_allow_html=True)
                    dugme_yeri.button(
                        f"{s['istek_sayisi']} istek ›",
                        key=f"sirket_dugme_{i}",
                        on_click=sirket_sec, args=(s["sirket"],),  # tıklanınca bu şirketi seç
                        type="primary" if s["sirket"] == secili["sirket"] else "secondary",  # seçili olan turkuaz
                        width="stretch",
                    )

        # ---------- SAĞ KART: seçilen şirketin detayı ----------
        # height="stretch": sağ kart, yanındaki liste kartının boyuna uzar (iki kutu eşit olur)
        with detay_yeri.container(border=True, height="stretch", key="kutu_sirket_detay"):
            st.subheader(f"{secili['sirket']} Detayları")
            logo_yeri, yazi_yeri = st.columns([1, 3], vertical_alignment="center")
            logo_goster(logo_yeri, secili["sirket"], 80)
            yazi_yeri.markdown(f"### {secili['sirket']}")
            yazi_yeri.caption(GRUP_ACIKLAMALARI.get(secili["grup"], ""))

            # Bilgi tablosu: solda başlık, sağda değer
            for baslik, deger in [("Kategori", secili["grup"]),
                                  ("İstek Sayısı", secili["istek_sayisi"]),
                                  ("Taraf Türü", "Üçüncü Taraf")]:  # sitenin kendisi bu listede yok
                sol, sag = st.columns(2)
                sol.markdown(f"<span style='color:#9CA3AF'>{baslik}</span>", unsafe_allow_html=True)
                sag.markdown(f"**{deger}**")

            # Bu şirkete hangi bilgi türleri gönderildi? Değerleri değil, yalnızca türleri gösteriyoruz.
            st.markdown("**Bu Şirkete Gönderilen Bilgiler**")
            bilgi_sayilari = sirket_bilgi_sayilari(tarama["durumlar"][secilen]["istekler"], site_alan_adi, liste)
            sirket_bilgileri = bilgi_sayilari.get(secili["sirket"], {})
            if not sirket_bilgileri:
                st.caption("Bilinen bir bilgi türü tespit edilmedi. IP adresiniz her istekte kendiliğinden gider.")
            # BILGI_ADLARI sırasıyla geziyoruz ki satırların yeri şirketten şirkete değişmesin
            for tur, ad in BILGI_ADLARI.items():
                if tur in sirket_bilgileri:
                    sol, sag = st.columns(2)
                    sol.markdown(f"<span style='color:#9CA3AF'>{ad}</span>", unsafe_allow_html=True)
                    sag.markdown(f"**{sirket_bilgileri[tur]} istekte** (toplam {secili['istek_sayisi']})")

            st.markdown("**En Çok Görülen Alanlar**")
            # Adresler haplar hâlinde (en çok istek giden önce); çok uzun olmasın diye ilk 6
            haplar = "".join(
                f"<span style='display:inline-block; margin:3px; padding:4px 12px; border-radius:999px; "
                f"border:1px solid #22D3F5; color:#E8EEFC; font-size:0.85rem;'>{adres}</span>"
                for adres in secili["alan_adlari"][:6]
            )
            st.markdown(haplar, unsafe_allow_html=True)

            # En çok istek giden şirket seçiliyse küçük bir bilgi notu
            if secili["sirket"] == sirket_satirlari[0]["sirket"]:
                st.info(f"{secili['sirket']}, bu sitede en çok istek giden üçüncü taraf şirkettir.",
                        icon=":material/info:")

        # Liste satırlarındaki düğmeler: yuvarlak hap görünümü
        st.markdown(
            """<style>
            .st-key-kutu_sirket_liste button { border-radius: 999px !important; }
            .st-key-kutu_sirket_liste button[kind="primary"] { background:#22D3F5 !important; color:#06122E !important;
                border-color:#22D3F5 !important; box-shadow:0 0 10px rgba(34,211,245,0.5); }
            </style>""",
            unsafe_allow_html=True,
        )


def ulke_satiri(kod, yuzde, cubuk):
    # Tek bir ülke satırı hazırlar: bayrak + ülke adı + çubuk + yüzde
    dosya = Path("assets/bayraklar") / f"{kod.lower()}.png"  # lower() küçük harf yapar: US -> us.png

    # 1) Bayrak
    if dosya.exists():  # exists() = bu dosya var mı?
        resim = base64.b64encode(dosya.read_bytes()).decode()  # resmi okur ve yazıya çevirir (HTML içine koyabilmek için)
        bayrak = f'<img src="data:image/png;base64,{resim}" style="width:30px; height:21px; object-fit:cover; border-radius:4px;">'
    else:  # bayrağı yoksa ("Bilinmiyor" gibi) dünya simgesi koy
        bayrak = '<span style="width:30px; text-align:center;">🌐</span>'

    # 2) Çubuk
    cubuk_html = ""  # başta boş, yani çubuk yok
    if cubuk:  # cubuk True gelirse çiz (sol kartta True, sağ kartta False vereceğiz)
        cubuk_html = (
            '<div style="flex:1; height:9px; border-radius:9px; background:rgba(60,110,220,0.25);">'  # soluk zemin
            f'<div style="width:{yuzde}%; height:9px; border-radius:9px; '  # parlak kısım, genişliği yüzde kadar
            'background:linear-gradient(90deg,#22D3F5,#1E90FF); box-shadow:0 0 8px #1E90FF;"></div></div>'  # rengi ve parıltısı
        )

    # 3) Parçaları birleştir (display:flex = yan yana diz, margin-left:auto = yüzdeyi en sağa it)
    return (
        '<div style="display:flex; align-items:center; gap:14px; padding:11px 0; '
        'border-top:1px solid rgba(31,182,255,0.15);">'
        f'{bayrak}<span style="width:140px;">{ulke_adi_bul(kod)}</span>{cubuk_html}'
        f'<b style="margin-left:auto; width:48px; text-align:right;">%{yuzde}</b></div>'
    )


with sekme_ulke:  # buradan sonrası "Ülkeler" sekmesinin içinde görünür
    durum_istekleri = tarama["durumlar"][secilen]["istekler"]  # sağ üstte seçilen durumun istekleri

    if not ULKE_DOSYASI.exists():  # ülke veritabanı bu bilgisayarda yoksa
        st.write("Ülke veritabanı dosyası bulunamadı, data/listeler klasörüne bakın.")

    else:
        okuyucu = geoip2.database.Reader(ULKE_DOSYASI)  # ülke veritabanını açar
        ip_ulke = ip_ulkeleri_bul(durum_istekleri, okuyucu)  # her IP'nin ülkesini bulur: {"8.8.8.8": "US"}
        ulke_sayilari = ulkeleri_say(durum_istekleri, site_alan_adi, ip_ulke)  # ülkeleri sayar: {"US": 5, "DE": 3}

        if not ulke_sayilari:  # sözlük boşsa, yani hiç ülke çıkmadıysa
            with st.container(border=True, key="kutu_ulke_bos"):  # adı kutu_ ile başlayan her kutu lacivert tasarımı alır
                st.subheader("Verilerin İletildiği Ülkeler")
                if tarama["durumlar"][secilen]["basarili"]:  # ölçüm yapıldı ama istek gitmedi
                    st.write("Bu durumda başka hiçbir şirketin sunucusuna istek gitmedi.")
                else:  # ölçüm yapılamadı
                    st.write("Bu durum ölçülemedi, bu yüzden isteklerin hangi ülkelere gittiğini bilmiyoruz.")

        else:
            yuzdeler = ulke_yuzdeleri(ulke_sayilari)  # [("US", 50), ("DE", 30), ...]
            harita_yeri, sag_yer = st.columns([2, 1])  # sayfayı ikiye böler, sol taraf sağın 2 katı geniş

            # ---------- SOL KART: harita + çubuklar ----------
            with harita_yeri.container(border=True, key="kutu_ulke_harita"):
                st.subheader("Verilerin İletildiği Ülkeler")

                enlemler = []  # noktaların yukarı-aşağı yeri
                boylamlar = []  # noktaların sağ-sol yeri
                yazilar = []  # fareyle noktanın üstüne gelince çıkacak yazılar
                for kod in ulke_sayilari:  # ülkeleri tek tek geziyoruz
                    if kod in ULKE_KONUMLARI:  # yerini biliyorsak ("Bilinmiyor" burada elenir)
                        enlem, boylam = ULKE_KONUMLARI[kod]  # ikiliyi ikiye ayırır: (39, 35) -> 39 ve 35
                        enlemler.append(enlem)  # append() listenin sonuna ekler
                        boylamlar.append(boylam)
                        yazilar.append(f"{ulke_adi_bul(kod)}: {ulke_sayilari[kod]} adres")  # "Almanya: 3 adres"

                harita = go.Figure()  # Figure = boş bir grafik; noktaları içine ekleyeceğiz

                # Işık: aynı yere üst üste saydam daireler koyuyoruz. Her satır: (büyüklük, opaklık, renk)
                # Hiçbiri tam dolu değil; ortada hepsi üst üste bindiği için orası parlak ama saydam görünüyor.
                isik_katmanlari = []
                for buyukluk in [34, 30, 26, 22, 19, 16]:  # dıştaki geniş hale
                    isik_katmanlari.append((buyukluk, 0.07, "#3FE6FF"))  # 0.07 = çok saydam turkuaz
                for buyukluk in [13, 11, 9, 7, 6, 5, 4, 3]:  # ortaya doğru küçülen daireler
                    isik_katmanlari.append((buyukluk, 0.13, "#D6FBFF"))  # 0.13 = saydam, beyaza yakın

                for buyukluk, opaklik, renk in isik_katmanlari:
                    harita.add_trace(go.Scattergeo(  # add_trace = grafiğe yeni katman ekle, Scattergeo = haritaya nokta koyar
                        lat=enlemler,  # lat = enlem
                        lon=boylamlar,  # lon = boylam
                        text=yazilar,  # noktaların yazıları
                        hoverinfo="text",  # fareyle gelince yalnızca bizim yazımız çıksın
                        mode="markers",  # markers = nokta çiz, çizgi çizme
                        marker={"size": buyukluk, "color": renk, "opacity": opaklik, "line": {"width": 0}},  # line 0 = kenar çizgisi yok
                        showlegend=False,  # yanda "trace 0" gibi açıklama yazısı çıkmasın
                    ))

                harita.update_geos(  # haritanın görünüşünü ayarlar
                    projection_type="natural earth",  # yuvarlak dünyayı düz ekrana çizme şekli
                    bgcolor="rgba(0,0,0,0)",  # arka plan; sondaki 0 = tamamen saydam
                    showland=True,  # karaları boya
                    landcolor="#0A84FF",  # karaların rengi: canlı mavi
                    showcountries=False,  # ülke sınırlarını çizme
                    showcoastlines=False,  # kıyı çizgisi olmasın
                    showlakes=False,  # gölleri ayrıca boyama
                    showframe=False,  # etrafında çerçeve olmasın
                    lataxis_range=[-55, 80],  # alttan kes, Antarktika görünmesin
                )
                harita.update_layout(  # grafiğin genel ayarları
                    height=320,  # yükseklik (piksel)
                    margin={"l": 0, "r": 0, "t": 0, "b": 0},  # sol, sağ, üst, alt boşluk olmasın
                    paper_bgcolor="rgba(0,0,0,0)",  # grafiğin zemini de saydam
                    dragmode=False,  # fareyle sürüklenmesin
                )
                # Haritayı ekrana koyar; displayModeBar False = üstteki küçük araç çubuğunu gizle
                st.plotly_chart(harita, width="stretch", config={"displayModeBar": False})

                # Ülke çoksa kart çok uzamasın: 5'ten fazlaysa liste 260 piksellik alanda kaydırılır
                liste_boyu = 260 if len(yuzdeler) > 5 else "content"  # "content" = içindekiler kadar uzun
                with st.container(height=liste_boyu, border=False):
                    for kod, yuzde in yuzdeler:  # her ülke için çubuklu bir satır
                        st.markdown(ulke_satiri(kod, yuzde, True), unsafe_allow_html=True)  # True = HTML'e izin ver

            # ---------- SAĞ ÜST KART: en çok görülen 3 ülke ----------
            with sag_yer.container(border=True, key="kutu_ulke_ilk3"):
                st.subheader("En Çok Görülen Ülkeler")
                for kod, yuzde in yuzdeler[:3]:  # yalnızca ilk 3 ülke
                    st.markdown(ulke_satiri(kod, yuzde, False), unsafe_allow_html=True)  # False = çubuksuz

            # ---------- SAĞ ALT KART: toplam kaç ülke? ----------
            with sag_yer.container(border=True, key="kutu_ulke_bilgi"):
                ulke_adedi = len(ulke_sayilari)  # kaç farklı ülke var
                if "Bilinmiyor" in ulke_sayilari:  # "Bilinmiyor" gerçek bir ülke değil, sayma
                    ulke_adedi = ulke_adedi - 1
                st.markdown(f":material/info: İstekler **{ulke_adedi} farklı ülkedeki** sunuculara gitti.")  # ** = kalın yazı

            # caption = küçük ve soluk açıklama yazısı
            st.caption("Yüzdeler, bağlanılan adreslerin ülkelere dağılımıdır. Ülke, sunucunun bulunduğu yerdir; "
                       "şirketin merkezi farklı olabilir. IP Geolocation by DB-IP")


def ikonlu_baslik(ikon, baslik, donus=0):
    # Kart başlığı: solda neon ikon, sağda yazı. donus: ikonun rengini çevirir (0 mavi, -50 yeşil)
    resim = base64.b64encode(Path(f"assets/neon-icons/{ikon}").read_bytes()).decode()  # resmi yazıya çevir
    st.markdown(
        f"""<div style="display:flex; align-items:center; gap:10px; margin-bottom:6px;">
        <img src="data:image/png;base64,{resim}" style="width:36px; height:36px; object-fit:contain; filter:hue-rotate({donus}deg);">
        <span style="font-size:1.2rem; font-weight:700; color:white;">{baslik}</span></div>""",
        unsafe_allow_html=True,
    )


def noktali_satir(renk, yazi):
    # Renkli parlayan nokta + yanında yazı
    st.markdown(
        f"""<div style="display:flex; gap:10px; color:#E2E8F0; margin-bottom:4px;">
        <span style="flex:none; width:12px; height:12px; margin-top:6px; border-radius:50%; background:{renk}; box-shadow:0 0 8px {renk};"></span>
        <span style="flex:1;">{yazi}</span></div>""",
        unsafe_allow_html=True,
    )


with sekme_cerez:
    YESIL, MAVI = "#22E3B0", "#2F8BFF"  # yeşil: sitenin kendisi, mavi: başka şirketler

    # Seçilen durumun çerezleri; başka şirketlere ait olanlar üstte
    cerez_listesi = cerez_satirlari(secilen_veri["cerezler"], site_alan_adi, liste)
    toplam_cerez = len(cerez_listesi)
    ucuncu_adet = len([c for c in cerez_listesi if c["ucuncu_taraf"]])  # başka şirketlerin çerezleri
    birinci_adet = toplam_cerez - ucuncu_adet

    # ---------- BAŞLIK: çerez ikonu + özet cümlesi ----------
    ikon_yeri, yazi_yeri = st.columns([1, 9], vertical_alignment="center")
    ikon_yeri.image("assets/ikonlar/kart_cerez.png", width="stretch")
    with yazi_yeri:
        st.subheader("Çerezler")
        if not secilen_veri["basarili"]:
            st.write("Bu durum ölçülemediği için çerezleri gösteremiyoruz.")
        elif toplam_cerez == 0:
            st.write("Bu durumda tarayıcınıza hiç çerez yazılmadı.")
        else:
            st.write(f"Bu sitede toplam **{toplam_cerez} çerez** tespit edildi. "
                     f"Bunların **{ucuncu_adet} tanesi** başka şirketlere ait.")

    if toplam_cerez > 0:
        ucuncu_yuzde = round(ucuncu_adet / toplam_cerez * 100)
        birinci_yuzde = 100 - ucuncu_yuzde  # ikisinin toplamı hep 100 olsun

        dagilim_yeri, nedir_yeri, anlam_yeri = st.columns([1.2, 1, 1])

        # ---------- 1. KART: çerezlerin dağılımı ----------
        with dagilim_yeri.container(border=True, height="stretch", key="kutu_cerez_dagilim"):
            ikonlu_baslik("Set2/pie-chart.png", "Çerezlerin Dağılımı")
            cerez_halka = go.Figure(go.Pie(
                labels=["Birinci taraf", "Üçüncü taraf"], values=[birinci_adet, ucuncu_adet],
                hole=0.7, sort=False, direction="clockwise", textinfo="none",
                marker=dict(colors=[YESIL, MAVI], line=dict(color="#0a1330", width=2)),
                hovertemplate="<b>%{label}</b><br>%{value} çerez<extra></extra>",  # fareyle üstüne gelince
            ))
            cerez_halka.update_layout(
                height=190, showlegend=False, paper_bgcolor="rgba(0,0,0,0)", margin=dict(l=0, r=0, t=5, b=5),
                annotations=[  # halkanın ortasındaki yazılar
                    dict(text=f"<b>{toplam_cerez}</b>", x=0.5, y=0.6, showarrow=False, font=dict(size=30, color="white")),
                    dict(text="çerez", x=0.5, y=0.36, showarrow=False, font=dict(size=13, color="#94a3b8")),
                ],
            )
            st.plotly_chart(cerez_halka, config={"displayModeBar": False}, width="stretch", key="cerez_halka")
            noktali_satir(YESIL, f"Birinci taraf <b style='float:right'>%{birinci_yuzde} ({birinci_adet})</b>")
            noktali_satir(MAVI, f"Üçüncü taraf <b style='float:right'>%{ucuncu_yuzde} ({ucuncu_adet})</b>")

        # ---------- 2. KART: çerez nedir? ----------
        with nedir_yeri.container(border=True, height="stretch", key="kutu_cerez_nedir"):
            ikonlu_baslik("Set2/lightbulb.png", "Çerez Nedir?")
            st.write("Sitelerin sizi hatırlamak için tarayıcınıza kaydettiği küçük veri dosyalarıdır.")
            st.markdown(":green[:material/check_circle:] Oturumunuzu açık tutar  \n"  # satır sonundaki iki boşluk = alt satıra geç
                        ":green[:material/check_circle:] Tercihlerinizi hatırlar")
            st.divider()
            st.markdown(":orange[:material/error:] Bazıları ise reklam şirketlerinin sizi siteden siteye tanımasını sağlar.")

        # ---------- 3. KART: ne anlama geliyor? ----------
        with anlam_yeri.container(border=True, height="stretch", key="kutu_cerez_anlam"):
            ikonlu_baslik("Set2/shield-check.png", "Ne Anlama Geliyor?", donus=-50)
            noktali_satir(YESIL, f"<b>Birinci taraf (%{birinci_yuzde})</b><br>Ziyaret ettiğiniz sitenin adına kaydedilir.")
            noktali_satir(MAVI, f"<b>Üçüncü taraf (%{ucuncu_yuzde})</b><br>Başka şirketlere aittir, çoğu zaman reklam ve izleme içindir.")
            st.divider()
            st.markdown(":blue[:material/info:] Çerezleri tarayıcınızın ayarlarından silebilir veya engelleyebilirsiniz.")

        # ---------- ÇEREZ LİSTESİ ----------
        # Arama ve sıralama kutularına ince mavi kenar
        st.html("""<style>
        .st-key-kutu_cerez_liste [data-testid="stTextInputRootElement"], .st-key-kutu_cerez_liste .react-aria-ComboBox > [role="group"]
        { border:1px solid rgba(31,182,255,0.35); border-radius:10px; }
        </style>""")
        with st.container(border=True, key="kutu_cerez_liste"):
            ikonlu_baslik("Set2/clipboard-checklist.png", "Çerez Listesi")
            arama_yeri, taraf_yeri, sira_yeri = st.columns([2, 2, 1.6], vertical_alignment="center")
            cerez_aranan = arama_yeri.text_input("Çerez ara", placeholder="Çerez veya alan adı ara...",
                                                 icon=":material/search:", label_visibility="collapsed")
            taraf = taraf_yeri.segmented_control("Tür", ["Tümü", "1. Taraf", "3. Taraf"],
                                                 default="Tümü", required=True, label_visibility="collapsed")
            siralama = sira_yeri.selectbox("Sıralama", ["Şirkete göre", "Uzun süreli önce", "Kısa süreli önce"],
                                           label_visibility="collapsed")

            # Arama ve tür seçimine uyan çerezler kalsın
            gosterilen = []
            for c in cerez_listesi:
                if cerez_aranan.strip().lower() not in (c["ad"] + " " + c["alan_adi"]).lower():
                    continue  # aranan yazı geçmiyor, sıradakine geç
                if taraf == "1. Taraf" and c["ucuncu_taraf"]:
                    continue
                if taraf == "3. Taraf" and not c["ucuncu_taraf"]:
                    continue
                gosterilen.append(c)
            if siralama != "Şirkete göre":  # reverse=True: büyükten küçüğe
                gosterilen.sort(key=lambda c: c["sure_gun"], reverse=(siralama == "Uzun süreli önce"))

            if not gosterilen:
                st.info("Bu aramaya uyan çerez bulunamadı.")
            else:
                st.dataframe(
                    pd.DataFrame([{
                        "Çerez Adı": c["ad"],
                        "Alan Adı": c["alan_adi"],
                        "Tür": ["3. Taraf" if c["ucuncu_taraf"] else "1. Taraf"],  # liste: renkli rozet olsun diye
                        "Saklama Süresi": sure_yazisi(c["sure_gun"]),
                        "Ne İşe Yarar?": c["amac"],
                    } for c in gosterilen]),
                    hide_index=True, height=min(320, 38 + 35 * len(gosterilen)),  # az satır varsa tablo kısa olsun
                    column_config={"Tür": st.column_config.MultiselectColumn(
                        "Tür", options=["1. Taraf", "3. Taraf"], color=["#10B981", "#7C3AED"])},
                )
            st.caption("\"Ne İşe Yarar?\" sütunu çerezin yaygın adına veya ait olduğu şirketin işine bakılarak yazılır. "
                       "Birinci taraf görünen bazı çerezleri de Google gibi şirketler kullanır.")

    # 5) İstek tablosu teknik, sıradan kullanıcı için değil: açılır bölümün içine koyuyoruz.
    with st.expander("Teknik ayrıntılar: sitenin yaptığı bütün istekler"):
        istekler = tarama["durumlar"][secilen]["istekler"]
        st.dataframe(istekler)


def genel_bakisa_don():
    # Düğmeye basılınca çalışır: sekme sayısını 1 artırır, sekmeler Genel Bakış'tan başlar
    st.session_state["sekme_no"] = st.session_state.get("sekme_no", 0) + 1


def durum_karti(ikon, donus, renk, baslik, durum):
    # Üstteki üç karttan birinin HTML'ini hazırlar: ikon, şirket sayısı ve sağda yüzde halkası
    resim = base64.b64encode(Path(f"assets/neon-icons/{ikon}").read_bytes()).decode()
    veri = tarama["durumlar"][durum]
    if veri["basarili"]:
        birinci, ucuncu = taraf_sayilari(veri["istekler"], site_alan_adi)  # sitenin kendine / başkalarına giden istekler
        yuzde = round(ucuncu / (birinci + ucuncu) * 100) if birinci + ucuncu else 0
        halka_yazisi = f"%{yuzde}"
        aciklama = f"{birinci + ucuncu} isteğin {ucuncu} tanesi başka şirketlere gitti."
    else:
        yuzde, halka_yazisi, aciklama = 0, "-", "Bu durum ölçülemedi, karşılaştırmaya katılmıyor."
    return f"""<div class="durum-kart" style="border-color:{renk}88; background:linear-gradient(35deg, {renk}33, rgba(17,28,61,0.85) 50%);">
<img src="data:image/png;base64,{resim}" style="filter:hue-rotate({donus}deg);">
<div style="flex:1;"><div class="durum-baslik">{baslik}</div><div class="durum-sayi">{sayi_yazisi(sayilar[durum])}</div><div class="durum-aciklama">{aciklama}</div></div>
<div class="durum-halka" style="background:conic-gradient({renk} {yuzde}%, rgba(148,163,184,0.25) 0);"><span>{halka_yazisi}</span></div></div>"""


with sekme_karsi:
    # Her durumun kendi rengi var; kartlarda ve grafikte aynı renkler kullanılıyor
    DURUM_RENKLERI = {"izin_yok": "#1FB6FF", "reddet": "#A855F7", "kabul_et": "#22E3B0"}

    # ---------- ÜSTTEKİ ÜÇ KART ----------
    st.markdown(
        """<style>
        .durum-kartlar { display:grid; grid-template-columns:repeat(auto-fit, minmax(290px, 1fr)); gap:16px; }  /* yer darsa alta geçer */
        .durum-kart { display:flex; align-items:center; gap:14px; padding:16px; border:1px solid; border-radius:16px; }
        .durum-kart img { width:48px; height:48px; object-fit:contain; }
        .durum-baslik { color:#e8eefc; font-weight:600; }
        .durum-sayi { color:white; font-size:1.7rem; font-weight:800; line-height:1.3; }
        .durum-aciklama { color:#94a3b8; font-size:0.8rem; }
        .durum-halka { flex:none; width:76px; height:76px; border-radius:50%; display:flex; align-items:center; justify-content:center; }
        .durum-halka span { width:58px; height:58px; border-radius:50%; background:#101a3a; color:white; font-weight:700; display:flex; align-items:center; justify-content:center; }  /* ortadaki koyu daire */
        </style><div class="durum-kartlar">"""
        + durum_karti("Set2/user-target.png", 0, DURUM_RENKLERI["izin_yok"], "Hiçbir şeye tıklamadan", "izin_yok")
        + durum_karti("Set1/close.png", 65, DURUM_RENKLERI["reddet"], "\"Reddet\" dedikten sonra", "reddet")
        + durum_karti("Set1/check.png", -50, DURUM_RENKLERI["kabul_et"], "\"Kabul et\" dedikten sonra", "kabul_et")
        + "</div>",
        unsafe_allow_html=True,
    )
    st.caption("Büyük sayı: takipçi şirket sayısı. Halka: isteklerin yüzde kaçının başka şirketlere gittiği.")

    aktarim_yeri, tur_yeri = st.columns([2, 3])

    # ---------- SOL KART: seçilen durumda istekler kime gitti? ----------
    with aktarim_yeri.container(border=True, height="stretch", key="kutu_karsi_aktarim"):
        ikonlu_baslik("Set2/pie-chart.png", "Seçimine göre veri aktarımı")
        birinci, ucuncu = taraf_sayilari(secilen_veri["istekler"], site_alan_adi)
        toplam_istek = birinci + ucuncu
        if not secilen_veri["basarili"] or toplam_istek == 0:
            st.info(f"\"{durum_adlari[secilen]}\" durumu ölçülemedi. Yukarıdan başka bir durum seçin.")
        else:
            ucuncu_yuzde = round(ucuncu / toplam_istek * 100)
            aktarim_halka = go.Figure(go.Pie(
                labels=["Sitenin kendisi", "Başka şirketler"], values=[birinci, ucuncu],
                hole=0.7, sort=False, direction="clockwise", textinfo="none",
                marker=dict(colors=["#22E3B0", "#2F8BFF"], line=dict(color="#0a1330", width=2)),
                hovertemplate="<b>%{label}</b><br>%{value} istek<extra></extra>",
            ))
            aktarim_halka.update_layout(
                height=190, showlegend=False, paper_bgcolor="rgba(0,0,0,0)", margin=dict(l=0, r=0, t=5, b=5),
                annotations=[
                    dict(text=f"<b>{toplam_istek}</b>", x=0.5, y=0.6, showarrow=False, font=dict(size=28, color="white")),
                    dict(text="istek", x=0.5, y=0.36, showarrow=False, font=dict(size=13, color="#94a3b8")),
                ],
            )
            st.plotly_chart(aktarim_halka, config={"displayModeBar": False}, width="stretch", key="aktarim_halka")
            noktali_satir("#22E3B0", f"Sitenin kendisi <b style='float:right'>%{100 - ucuncu_yuzde} ({birinci})</b>")
            noktali_satir("#2F8BFF", f"Başka şirketler <b style='float:right'>%{ucuncu_yuzde} ({ucuncu})</b>")
            st.caption(f"Gösterilen durum: **{durum_adlari[secilen]}**. Sayfanın üstünden değiştirebilirsiniz.")

    # ---------- SAĞ KART: çerez türleri, üç durum yan yana ----------
    with tur_yeri.container(border=True, height="stretch", key="kutu_karsi_tur"):
        ikonlu_baslik("Set2/bar-chart.png", "Hangi tür çerezler daha yaygın?")
        tur_grafik = go.Figure()
        for durum, renk in DURUM_RENKLERI.items():
            veri = tarama["durumlar"][durum]
            if not veri["basarili"]:  # ölçülemeyen durumun çubuğu çizilmez
                continue
            tur_sayilari = cerez_turu_sayilari(veri["cerezler"], site_alan_adi, liste)
            tur_grafik.add_trace(go.Bar(
                name=durum_adlari[durum], x=CEREZ_TURLERI, y=[tur_sayilari[t] for t in CEREZ_TURLERI],
                marker_color=renk, text=[tur_sayilari[t] for t in CEREZ_TURLERI], textposition="outside",
                textfont=dict(color="white", size=13), cliponaxis=False,
                hovertemplate="<b>%{x}</b><br>%{y} çerez<extra></extra>",
            ))
        tur_grafik.update_layout(
            barmode="group", height=300, barcornerradius=6, bargap=0.35, showlegend=True,
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=dict(color="white"),
            margin=dict(l=10, r=10, t=45, b=10), legend=dict(orientation="h", x=1, xanchor="right", y=1.2),
            xaxis=dict(tickfont=dict(size=13)),
            yaxis=dict(gridcolor="rgba(148,163,184,0.15)", color="#94a3b8", nticks=6, rangemode="tozero"),
        )
        if tur_grafik.data:  # en az bir durum ölçüldüyse
            st.plotly_chart(tur_grafik, config={"displayModeBar": False}, width="stretch", key="tur_grafik")
        else:
            st.info("Bu site ölçülemediği için çerez türleri gösterilemiyor.")

    # ---------- ALT KART: genel değerlendirme ----------
    with st.container(border=True, key="kutu_karsi_ozet"):
        yazi_yeri, dugme_yeri = st.columns([5, 1.2], vertical_alignment="center")
        with yazi_yeri:
            ikonlu_baslik("Set2/lightbulb.png", "Genel Değerlendirme")
            st.write(karsilastirma_yazisi(harf, sayilar["izin_yok"], sayilar["reddet"], sayilar["kabul_et"]))
        dugme_yeri.button("Detayları Gör", icon=":material/arrow_forward:", icon_position="right",
                          on_click=genel_bakisa_don, width="stretch")
