# Çerez İzi - Türkiye Paneli
# Görevi: taranan bütün sitelerin özetini tek sayfada göstermek.

import base64  # resmi yazıya çevirmek için (HTML içinde resim göstermek için gerekiyor)
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from cerez_izi.analiz.panel import (tum_siteler_ozeti, panel_kartlari, yuzde_hesapla, kategorileri_oku,
                                    kategori_ozeti, tum_sitelerde_kime_gidiyor)
from cerez_izi.analiz.takipci import tracker_radar_oku

# Kategorilerin ekranda görünecek Türkçe adları.
KATEGORI_ADLARI = {
    "haber": "Haber",
    "e-ticaret": "E-ticaret",
    "bankacilik": "Bankacılık",
    "egitim": "Eğitim",
    "kamu": "Kamu",
}


# ---------- Verileri yükleme ----------

# @st.cache_data: "sonucu hatırla" demek. Dosyalar büyük, her tıklamada yeniden okumayalım.
@st.cache_data
def liste_yukle():
    return tracker_radar_oku()


@st.cache_data
def ozetleri_yukle():
    # Yalnızca siteler.csv'deki siteler: deneme taramaları (Temu, Instagram gibi) sayılara karışmasın
    return tum_siteler_ozeti("data/sonuclar", liste_yukle(), kategorileri_oku("data/siteler.csv"))


@st.cache_data
def kime_gidiyor_yukle():
    return tum_sitelerde_kime_gidiyor("data/sonuclar", liste_yukle(), kategorileri_oku("data/siteler.csv"))


ozetler = ozetleri_yukle()
kategoriler = kategorileri_oku("data/siteler.csv")  # {"hurriyet.com.tr": "haber", ...}
kart = panel_kartlari(ozetler)


# ---------- Küçük yardımcılar ----------

def ikon_yazisi(yol):
    # Resmi HTML içinde kullanılabilecek yazıya çevirir.
    return "data:image/png;base64," + base64.b64encode(Path(yol).read_bytes()).decode()


def bolum_basligi(ikon, baslik):
    # Kutuların üstündeki "ikon + başlık" satırı
    st.markdown(
        f"""<div style="display:flex; align-items:center; gap:10px; margin-bottom:6px;">
        <img src="{ikon_yazisi('assets/neon-icons/' + ikon)}" style="width:34px; height:34px; object-fit:contain;">
        <span style="font-size:1.3rem; font-weight:700; color:white;">{baslik}</span></div>""",
        unsafe_allow_html=True,
    )


def sayi_yazisi(sayi):
    # Sayı varsa "5 şirket", None ise (ölçülemediyse) "ölçülemedi"
    if sayi is None:
        return "ölçülemedi"
    return f"{sayi} şirket"


# ---------- Sayfa başlığı ----------

# Solda başlık; ışıklı Türkiye haritası Ana Sayfa'daki dünya gibi arkada, büyük duruyor.
st.html("""<style>
    .panel-ust { position:relative; height:265px; display:flex; flex-direction:column; justify-content:center; }
    .panel-ust img {
        position:absolute; right:-40px; top:-95px;   /* sağ üst köşeye yasla, yukarı taşır */
        width:clamp(440px, 60%, 720px); max-width:none;  /* sayfanın %60'ı; en az 440, en çok 720 piksel */
        pointer-events:none;                         /* harita tıklamaları engellemesin */
        mask-image:linear-gradient(to bottom, black 70%, transparent 98%);  /* altı kartlara doğru silikleşsin */
    }
    .panel-etiket { color:#1fb6ff; font-size:1.1rem; font-weight:700; margin-bottom:10px; }  /* en üstteki küçük "Türkiye Paneli" */
    .panel-ad { font-size:clamp(2rem, 3.6vw, 3.4rem); font-weight:800; color:white; line-height:1.12; }  /* clamp: ekrana göre büyür küçülür */
    .panel-ad span { color:#1fb6ff; }                                /* Ana Sayfa başlığındaki mavi */
    .panel-alt { color:#b6c4de; font-size:1.05rem; margin-top:12px; }
    @media (max-width:1300px) { .panel-ust img { opacity:0.45; } }   /* dar ekranda yazı haritanın üstüne gelir: harita solsun ki okunsun */
    .panel-ust div { position:relative; z-index:1; }  /* yazılar haritanın önünde */
</style>""")
st.markdown(
    f"""<div class="panel-ust">
    <img src="{ikon_yazisi('assets/turkiye_haritasi.png')}">
    <div class="panel-etiket">Türkiye Paneli</div>
    <div class="panel-ad">Türkiye'deki siteler<br><span>verilerinizi kimlere</span><br>gönderiyor?</div>
    <div class="panel-alt">{len(ozetler)} siteyi taradık, sonuçları burada topladık.</div></div>""",
    unsafe_allow_html=True,
)


# ---------- Üstteki dört kart ----------

takip_yuzde = yuzde_hesapla(kart["takipli_site"], kart["olculen_site"])
reddet_yuzde = yuzde_hesapla(kart["reddet_takipli_site"], kart["reddet_olculen_site"])
ortalama = str(kart["ortalama_sirket"]).replace(".", ",")  # Türkçede ondalık virgülle yazılır: 6,9

# Her satır: ikon, renk, ikonun renk dönüşü, başlık, sayı, açıklama
# (İkonların hepsi mavi; "hue-rotate" rengi çevirerek yeşil, mor, turuncu yapıyor.)
kartlar = [
    ("Set2/globe.png", "#1FB6FF", 0, "Ölçülen site", kart["olculen_site"],
     f"Taranan {len(ozetler)} siteden"),
    ("Set2/user-target.png", "#22E3B0", -50, "Hiçbir şeye tıklamadan takip", f"%{takip_yuzde}",
     f"{kart['olculen_site']} sitenin {kart['takipli_site']} tanesinde"),
    ("Set2/warning.png", "#A855F7", 65, "\"Reddet\" sonrası takip", f"%{reddet_yuzde}",
     f"\"Reddet\" ölçülen {kart['reddet_olculen_site']} sitenin {kart['reddet_takipli_site']} tanesinde"),
    ("Set2/users-group.png", "#FF9F43", 180, "Site başına ortalama şirket", ortalama,
     "Hiçbir şeye tıklamadan takip eden"),
]

kart_html = ""  # dört kartın HTML'ini burada biriktiriyoruz
for ikon, renk, donus, baslik, deger, aciklama in kartlar:
    kart_html += f"""<div class="panel-kart" style="border-color:{renk}66; background:linear-gradient(35deg, {renk}33, rgba(17,28,61,0.85) 45%);">
<img src="{ikon_yazisi('assets/neon-icons/' + ikon)}" style="filter:hue-rotate({donus}deg);">
<div><div class="panel-baslik">{baslik}</div><div class="panel-sayi">{deger}</div><div class="panel-aciklama">{aciklama}</div></div></div>"""

st.markdown(
    """<style>
    .panel-kartlar { position:relative; z-index:1; display:grid; grid-template-columns:repeat(auto-fit, minmax(230px, 1fr)); gap:16px; margin:10px 0; }  /* yer darsa kartlar alta geçer */
    .panel-kart { display:flex; align-items:center; gap:14px; padding:16px; border:1px solid; border-radius:16px; }
    .panel-kart img { width:56px; height:56px; object-fit:contain; }
    .panel-baslik { color:#e8eefc; font-size:0.95rem; font-weight:600; }
    .panel-sayi { color:white; font-size:2rem; font-weight:800; line-height:1.25; }
    .st-key-kutu_siteler [data-testid="stTextInputRootElement"], .st-key-kutu_siteler .react-aria-ComboBox > [role="group"]
    { border:1px solid rgba(31,182,255,0.35); border-radius:10px; }  /* arama ve kategori kutusunun kenarı */
    .panel-aciklama { color:#94a3b8; font-size:0.8rem; }
    </style>"""
    + f'<div class="panel-kartlar">{kart_html}</div>',
    unsafe_allow_html=True,
)


# ---------- Taranan Siteler tablosu ----------

with st.container(border=True, key="kutu_siteler"):
    baslik_yeri, arama_yeri, kategori_yeri = st.columns([3, 1.6, 1.4], vertical_alignment="center")
    with baslik_yeri:
        bolum_basligi("Set2/clipboard-checklist.png", "Taranan Siteler")
    aranan = arama_yeri.text_input("Site ara", placeholder="Site ara...", icon=":material/search:",
                                   label_visibility="collapsed")
    secilen_kategori = kategori_yeri.selectbox(
        "Kategori", ["hepsi"] + list(KATEGORI_ADLARI), label_visibility="collapsed",
        format_func=lambda k: KATEGORI_ADLARI.get(k, "Tüm Kategoriler"),  # ekranda Türkçe ad görünsün
    )

    satirlar = []
    for ozet in ozetler:
        kategori = kategoriler.get(ozet["site"], "")
        if aranan.strip().lower() not in ozet["site"]:  # aranan yazı site adında geçmiyorsa atla
            continue
        if secilen_kategori != "hepsi" and kategori != secilen_kategori:  # başka kategoriyse atla
            continue
        satirlar.append({
            "Site": ozet["site"],
            "Kategori": KATEGORI_ADLARI.get(kategori, kategori),
            "Hiçbir şeye tıklamadan": sayi_yazisi(ozet["izin_yok"]),
            "\"Reddet\" sonrası": sayi_yazisi(ozet["reddet"]),
            "\"Kabul et\" sonrası": sayi_yazisi(ozet["kabul_et"]),
            "Not": [ozet["not"]],  # liste olarak veriyoruz ki renkli rozet olarak görünsün
        })

    if not satirlar:
        st.info("Bu aramaya uyan site bulunamadı.")
    else:
        secim = st.dataframe(
            pd.DataFrame(satirlar), hide_index=True, height=320,
            on_select="rerun", selection_mode="single-cell",  # bir hücreye tıklanınca sayfa bize haber verir
            key="site_tablosu",
            column_config={"Not": st.column_config.MultiselectColumn(
                "Not", width="small", options=["A", "B", "C", "D", "E", "—"],
                color=["#0EA5E9", "#2563EB", "#10B981", "#F59E0B", "#9333EA", "#475569"])},
        )
        st.caption("Bir siteye tıklayın, gizlilik raporu açılsın.")

        # Tıklanan hücre: (satır numarası, sütun adı). Satırdaki sitenin raporunu açıyoruz.
        if secim.selection.cells:
            satir_no = secim.selection.cells[0][0]
            if satir_no < len(satirlar):
                st.session_state["rapor_sitesi"] = Path("data/sonuclar") / f"{satirlar[satir_no]['Site']}.json"
                st.switch_page("pages/1_Site_Raporu.py")


# ---------- Alttaki iki grafik ----------

halka_kutusu, kategori_kutusu = st.columns(2)

with halka_kutusu.container(border=True, height="stretch", key="kutu_kime"):
    bolum_basligi("Set2/pie-chart.png", "Verileriniz kime gidiyor?")
    gruplar = kime_gidiyor_yukle()  # {"Sitenin kendisi": 9000, "Reklam şirketleri": 5000, ...}
    halka_renkleri = ["#1FB6FF", "#2563EB", "#22E3B0", "#FF9F43", "#64748B"]
    toplam_istek = sum(gruplar.values())

    halka = go.Figure(go.Pie(
        labels=list(gruplar), values=list(gruplar.values()),
        hole=0.68, sort=False, direction="clockwise", textinfo="none",
        marker=dict(colors=halka_renkleri, line=dict(color="#0a1330", width=2)),
        hovertemplate="<b>%{label}</b><br>%{value} istek<extra></extra>",
    ))
    halka.update_layout(
        height=240, showlegend=False, paper_bgcolor="rgba(0,0,0,0)", margin=dict(l=0, r=0, t=5, b=5),
        annotations=[
            dict(text=f"<b>{kart['olculen_site']}</b>", x=0.5, y=0.58, showarrow=False, font=dict(size=34, color="white")),
            dict(text="site", x=0.5, y=0.38, showarrow=False, font=dict(size=15, color="#94a3b8")),
        ],
    )
    halka_yeri, aciklama_yeri = st.columns([1, 1], vertical_alignment="center")
    halka_yeri.plotly_chart(halka, config={"displayModeBar": False}, width="stretch", key="halka_kime")

    # Halkanın yanındaki renkli noktalı liste
    for (grup, sayi), renk in zip(gruplar.items(), halka_renkleri):
        yuzde = yuzde_hesapla(sayi, toplam_istek)
        yuzde_yazisi = f"%{yuzde}"
        if sayi > 0 and yuzde == 0:  # az da olsa istek var; "%0" yazarsak hiç yokmuş gibi anlaşılır
            yuzde_yazisi = "&lt;%1"  # &lt; HTML'de < işareti demek
        aciklama_yeri.markdown(
            f"""<div style="display:flex; align-items:center; gap:10px; color:#E2E8F0;">
            <span style="width:12px; height:12px; border-radius:50%; background:{renk}; box-shadow:0 0 8px {renk};"></span>
            <span style="flex:1;">{grup}</span><b>{yuzde_yazisi}</b></div>""",
            unsafe_allow_html=True,
        )
    st.caption("Hiçbir şeye tıklamadan giden bütün isteklerin dağılımı. "
               "Bilinmeyen: şirket listemizde türü yazmayan adresler.")

with kategori_kutusu.container(border=True, height="stretch", key="kutu_kategori"):
    bolum_basligi("Set2/bar-chart.png", "Kategoriye göre takip")
    kategori_sayilari = kategori_ozeti(ozetler, kategoriler)

    # Her kategori için (ad, yüzde, takipli site, ölçülen site); yüzdesi çok olan başa gelsin
    cubuklar = []
    for kategori, sayilar in kategori_sayilari.items():
        cubuklar.append((KATEGORI_ADLARI.get(kategori, kategori), yuzde_hesapla(sayilar["takipli"], sayilar["olculen"]),
                         sayilar["takipli"], sayilar["olculen"]))
    cubuklar.sort(key=lambda c: -c[1])  # c[1] = yüzde; eksi işareti büyükten küçüğe sıralar

    cubuk_grafik = go.Figure(go.Bar(
        x=[c[0] for c in cubuklar], y=[c[1] for c in cubuklar],
        text=[f"<b>%{c[1]}</b>" for c in cubuklar], textposition="outside",  # yüzdeyi çubuğun üstüne yaz
        textfont=dict(color="white", size=14), cliponaxis=False,
        marker_color=["#22D3F5", "#2F8BFF", "#22E3B0", "#FF9F43", "#A855F7"][:len(cubuklar)],
        customdata=[[c[2], c[3]] for c in cubuklar],  # fareyle üstüne gelince gösterilecek sayılar
        hovertemplate="<b>%{x}</b><br>%{customdata[1]} sitenin %{customdata[0]} tanesi<extra></extra>",
    ))
    cubuk_grafik.update_layout(
        height=270, barcornerradius=6, bargap=0.4,
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=10, r=10, t=30, b=10), font=dict(color="white"),
        xaxis=dict(tickfont=dict(size=13)),
        yaxis=dict(range=[0, 105], tickvals=[0, 25, 50, 75, 100],
                   ticktext=["%0", "%25", "%50", "%75", "%100"],  # eksende görünen yazılar
                   gridcolor="rgba(148,163,184,0.15)", color="#94a3b8"),
    )
    st.plotly_chart(cubuk_grafik, config={"displayModeBar": False}, width="stretch", key="cubuk_kategori")
    st.caption("Hiçbir şeye tıklamadan takipçi şirkete veri giden sitelerin, kategorideki ölçülen sitelere oranı.")

ucuncu_yuzde = yuzde_hesapla(kart["ucuncu_tarafli_site"], kart["olculen_site"])
st.caption(f":material/info: Ölçülen sitelerin %{ucuncu_yuzde}'i üçüncü taraflara istek yapıyor "
           "(CDN ve yazı tipi gibi takip amaçlı olmayan servisler dahil). "
           f"{len(ozetler) - kart['olculen_site']} site ölçülemediği için not verilmedi.")
