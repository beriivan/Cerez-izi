# Çerez İzi - Ana Sayfa
# Görevi: kullanıcıyı karşılamak ve site adresini almak.

import streamlit as st
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent/"cerez_izi"/"olcum"))
from uc_durum import siteyi_uc_durumda_tara
# --- Görünüm kuralları (CSS) ---
# Her kural yalnızca "key" verdiğimiz kutuya uygulanır (st-key-arama, st-key-hero).
st.html("""
<style>
/* Arama çubuğunun dış kutusu: hap şeklinde, parlayan */
.st-key-arama {
    width: calc(200% + 1rem) !important;          /* iki sütun + aradaki boşluk: sayfanın sonuna kadar */
    max-width: none !important;                   /* Streamlit'in "sütundan geniş olamaz" sınırını kaldır */
    position: relative; z-index: 1;               /* taşan kısım resmin önünde dursun */
    margin-top: 18px;                             /* üstteki yazıyla arasında boşluk */
    background: rgba(17,28,61,0.35);              /* aynı lacivert ama %35 dolu, gerisi saydam */
    backdrop-filter: blur(6px);                   /* arkasını hafif bulanıklaştır: buzlu cam etkisi */
    border: 1px solid rgba(31,182,255,0.45);      /* ince mavi kenarlık */
    border-radius: 999px;                         /* köşeleri tamamen yuvarla: hap şekli */
    padding: 2px 6px 2px 22px;                    /* içten boşluk (üst sağ alt sol) */
    box-shadow: 0 0 22px rgba(31,182,255,0.25);   /* etrafında hafif mavi parlama */
}
/* Başlığın yanındaki otomatik zincir (bağlantı) ikonunu gizle */
[data-testid="stHeaderActionElements"] { display: none; }
/* Yazı kutusunun kendi gri çerçevesini gizle: hap kutusunun içinde görünmez olsun */
.st-key-arama [data-testid="stTextInput"] div {
    background: transparent !important; border: none !important; box-shadow: none !important;
}
/* Sağdaki ok butonu: daire */
.st-key-arama [data-testid="stBaseButton-primary"] {   /* yalnızca bizim mavi buton (resmin tam ekran butonu değil) */
    border-radius: 50% !important; width: 52px; height: 52px; min-height: 52px; padding: 0;
    background: radial-gradient(circle, #0b2a6b 0%, #06153d 70%) !important;  /* ortası biraz açık lacivert daire */
    border: 2px solid #1fb6ff !important;                                    /* parlak mavi kenar */
    box-shadow: 0 0 14px rgba(31,182,255,0.75),                             /* dışa mavi parlama */
                inset 0 0 10px rgba(31,182,255,0.45) !important;            /* içe hafif parlama */
}
/* Butonun içindeki ok işareti: açık mavi, parlayan */
.st-key-arama [data-testid="stBaseButton-primary"] [data-testid="stIconMaterial"] {
    color: #8fe6ff !important;                                               /* açık camgöbeği */
    font-size: 1.9rem !important;                                            /* ok işaretinin büyüklüğü */
    text-shadow: 0 0 8px rgba(31,182,255,0.9);                               /* ok işaretine parlama */
}
/* Fare üstüne gelince biraz daha parlasın */
.st-key-arama [data-testid="stBaseButton-primary"]:hover {
    box-shadow: 0 0 22px rgba(31,182,255,1), inset 0 0 12px rgba(31,182,255,0.6) !important;
}
/* Sağdaki büyük resim: biraz büyüt, kenarlarını silikleştir ki sayfaya karışsın */
.st-key-hero img {
    mask-image: radial-gradient(ellipse at center, black 55%, transparent 75%);
    transform: scale(1.3);
}
/* Ana sayfa kartları: adı "kart_" ile başlayan her kutu (kart_robot-ai gibi) */
[class*="st-key-kart_"] {
    background: #111c3d;                          /* lacivert zemin */
    border: 1px solid rgba(31,182,255,0.35);      /* ince mavi kenarlık */
    border-radius: 18px;                          /* yuvarlak köşeler */
    padding: 14px 12px 16px;                      /* içten boşluk */
    box-shadow: 0 0 18px rgba(31,182,255,0.18);   /* hafif mavi parlama */
    align-items: center;                          /* içindekileri yatayda ortala */
    gap: 0.2rem;                                  /* resim ve yazılar arası küçük boşluk */
    flex: 1;                                      /* sütunun kalan yüksekliğini doldur: dört kart aynı boyda */
}
.kart-baslik   { text-align: center; font-size: 1.15rem; font-weight: 700; margin: 0; color: #fff; }   /* beyaz kalın başlık */
.kart-aciklama { text-align: center; font-size: 0.85rem; color: #9fb3d9; margin: 0; }                 /* gri-mavi açıklama */
[class*="st-key-kart_"] img {
    width: 100px; height: 100px;                  /* her ikon aynı kare alanda: başlıklar aynı hizada başlasın */
    object-fit: contain;                          /* ikonu bozmadan o kareye sığdır */
}
/* Kartların sütunlarını esnek kutu yap: en uzun kart kadar uzasınlar, kısa kartlar da o boya gelsin */
[data-testid="stColumn"]:has([class*="st-key-kart_"]) { display: flex; flex-direction: column; }
[data-testid="stColumn"]:has([class*="st-key-kart_"]) > [data-testid="stVerticalBlock"] { flex: 1; }
[data-testid="stColumn"]:has([class*="st-key-kart_"]) [data-testid="stLayoutWrapper"] { flex: 1; display: flex; flex-direction: column; }
/* --- Yükleme ekranı (tarama sırasında): küçük, tek satır --- */
.yukleme { display:flex; align-items:center; justify-content:center; gap:12px; padding:6px 0 10px; }  /* halka ve yazılar yan yana, ortada */
.halka {                                            /* dönen neon halka */
    width:26px; height:26px; border-radius:50%;     /* küçük daire */
    border:3px solid rgba(31,182,255,0.15);         /* sönük mavi halka */
    border-top-color:#1fb6ff; border-right-color:#7fe3ff;  /* üst ve sağ kenar parlak: dönünce "kuyruk" gibi görünür */
    box-shadow:0 0 12px rgba(31,182,255,0.55);      /* hafif parlama */
    animation: don 1s linear infinite;              /* "don" hareketini 1 saniyede bir, sonsuza kadar tekrarla */
}
@keyframes don { to { transform: rotate(360deg); } }  /* "don" hareketi: 360 derece dön */
.yukleme-baslik { font-size:1rem; font-weight:700; color:#e8eefc; text-shadow:0 0 8px rgba(31,182,255,0.6); }  /* parlayan beyaz yazı */
.yukleme-alt    { font-size:0.85rem; color:#9fb3d9; }  /* gri-mavi alt yazı */
</style>
""")

# --- Üst kısım: solda başlık + arama, sağda resim ---
sol, sag = st.columns([1, 1], vertical_alignment="center")  # iki eşit sütun, dikeyde ortalı
with sol:
    # st.title yazının bir kısmını boyayamaz; HTML ile yazıp ortadaki satırı <span> ile maviye boyuyoruz.
    st.markdown(
        '<h1 style="font-size:3.2rem;line-height:1.1;font-weight:800;margin:0">Web sitelerinin<br>'
        '<span style="color:#1fb6ff">gizlilik izlerini</span><br>keşfedin.</h1>',
        unsafe_allow_html=True,  # "bunu HTML olarak uygula"
    )
    st.write("Bir web sitesi seçin, çerez tercihlerini karşılaştırın ve verilerinizin nereye gittiğini öğrenin.")

    # Arama çubuğu: dünya ikonu + yazı kutusu + yuvarlak ok butonu, yan yana.
    with st.container(key="arama"):  # key: CSS bu kutuyu "st-key-arama" adıyla buluyor
        ikon, kutu, dugme = st.columns([1, 12, 1.2], vertical_alignment="center")  # dar ikon, geniş kutu, dar buton
        ikon.image("assets/ikonlar/dunya.svg", width=40)  # vektör dünya ikonu: her boyutta keskin
        adres = kutu.text_input(
            "Analiz edilecek web sitesi",  # ekranda gizli, ama Streamlit bir ad istiyor
            placeholder="Analiz edilecek web sitesi (örn. ornek.com.tr)",  # kutu boşken görünen gri yazı
            label_visibility="collapsed",  # üstteki etiketi gizle
        )
        basildi = dugme.button("", icon=":material/chevron_right:", type="primary")  # yazısız, sadece › işareti

with sag:
    with st.container(key="hero"):  # key: CSS bu resmi "st-key-hero" adıyla buluyor
        st.image("assets/hero.png")

# Yükleme ekranının yeri: arama çubuğunun hemen altı, kartların üstü.
# Boşken yer kaplamaz; tarama başlayınca içi dolacak.
yer = st.empty()

# --- Dört kart ---
# Her kart: (ikon dosyası, başlık, açıklama). Yazılar resimde değil, gerçek yazı: her ekranda keskin.
kartlar = [
    ("magnifier-cookie", "Site Analizi", "Çerez ve izleri inceleyin"),
    ("chart-growth", "Karşılaştırma", "Kabul ve ret sonuçlarını karşılaştırın"),
    ("globe-pins-large", "Ülke Dağılımı", "Verilerin hangi ülkelere gittiğini görün"),
    ("robot-ai", "Yapay Zekâ", "Bilinmeyen takipçilerin tahminini görün"),
]

for sutun, (dosya, baslik, aciklama) in zip(st.columns(4), kartlar):  # her sütuna bir kart; grup 3 değişkene açılıyor
    with sutun.container(key="kart_" + dosya):  # kutunun adı: kart_robot-ai gibi (CSS "kart_" ile başlayanları buluyor)
        st.image(f"assets/ikonlar/ana_kart/{dosya}.png")  # width VERMİYORUZ: verirsek Streamlit resmi kendisi küçültüp bulanıklaştırıyor; boyutu CSS veriyor
        st.markdown(
            f'<p class="kart-baslik">{baslik}</p><p class="kart-aciklama">{aciklama}</p>',  # başlık + açıklama, sınıf adlarıyla
            unsafe_allow_html=True,
        )

# --- Tarama: kartlardan SONRA ---
# Streamlit sayfayı yukarıdan aşağıya çizer. Tarama 1-2 dakika sürdüğü için kartlardan önce olursa
# kartlar tarama bitene kadar çizilmez. Bu yüzden önce kartları çizip taramayı en sona koyduk;
# yükleme ekranı yine de yukarıda ayırdığımız "yer"de (arama çubuğunun altında) görünür.
if basildi:
    adres = adres.strip()  # baştaki ve sondaki boşlukları at (yalnızca boşluk yazıldıysa boş kalır)
    if not adres:
        yer.warning("Önce bir site adresi yazın.")  # uyarı da arama çubuğunun altında çıksın
    else:
        # "ornek.com.tr" yazıldıysa başına https:// ekliyoruz.
        if not adres.startswith("http"):
            adres = "https://" + adres
        yer.html("""
        <div class="yukleme">
          <div class="halka"></div>
          <span class="yukleme-baslik">Site taranıyor…</span>
          <span class="yukleme-alt">Bu işlem 1-2 dakika sürebilir</span>
        </div>
        """)  # yükleme ekranını ayrılan yere koy (class adları yukarıdaki CSS kurallarıyla eşleşiyor)
        dosya_yolu = siteyi_uc_durumda_tara(adres)  # asıl tarama (Satı'nın fonksiyonu, değişmedi)
        yer.empty()  # tarama bitti: yükleme ekranını sil
        # Rapor sayfası bu siteyi seçili göstersin diye adını hafızaya yazıyoruz.
        st.session_state["son_taranan"] = Path("data/sonuclar") / Path(dosya_yolu).name
        # Tarama bitince rapor sayfasına geçiyoruz.
        st.switch_page("pages/1_Site_Raporu.py")
