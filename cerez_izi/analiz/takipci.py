# Çerez İzi - Takipçi eşleştirme
# Görevi: alan adından şirketi ve kategoriyi bulmak.


import json
from pathlib import Path




# Proje kök klasörü: bu dosya cerez_izi/analiz/ içinde, üç klasör yukarısı kök
KOK_KLASOR=Path(__file__).resolve().parent.parent.parent
TRACKER_RADAR_KLASORU=KOK_KLASOR/"data"/"listeler"/"tracker-radar-GB"

def tracker_radar_oku(klasor=TRACKER_RADAR_KLASORU):
    """Tracker Radar dosyalarını okur ve {alan adı: {şirket, kategoriler}} sözlüğü döndürür."""
    liste ={}
    for dosya in Path(klasor).glob("*.json"):
        try :
            with open (dosya,encoding="utf8") as file :
                veri=json.load(file)

        except Exception :
            continue
        alan_adi = veri.get("domain")
        if not alan_adi:
                    continue

        sahip=veri.get("owner") or{}
        liste[alan_adi]={
            "sirket":sahip.get("displayName")or sahip.get("name"),
            "kategoriler":veri.get("categories",[])}


    return liste



def takipci_bul(alan_adi, liste):
    """Alan adını listede arar. Bulursa şirket ve kategorileri, bulamazsa 'Bilinmiyor' döndürür."""
    # Küçük harfe çevir ve baştaki noktayı at: '.Reklam.com' -> 'reklam.com'
    alan_adi = alan_adi.lower().lstrip(".")
    if alan_adi in liste:
        return liste[alan_adi]
    return {"sirket": "Bilinmiyor", "kategoriler": []}

def durum_sirketleri(istekler,site_alan_adi,liste):
    sirketler=set()
    for istek in istekler:
        alan_adi = istek["alan_adi"]
        if sitenin_kendisi(alan_adi, site_alan_adi):
            continue

        sirket = takipci_bul(alan_adi, liste)["sirket"]
        if sirket == "Bilinmiyor":
            sirket = alan_adi
        sirketler.add(
            sirket)
    return sirketler

# Tracker Radar'ın İngilizce kategorilerini sade Türkçe gruplara çeviriyoruz.
KATEGORI_GRUPLARI = {
    "Advertising": "Reklam",
    "Ad Motivated Tracking": "Reklam",
    "Ad Fraud": "Reklam",
    "Action Pixels": "Reklam",
    "Analytics": "İstatistik",
    "Third-Party Analytics Marketing": "İstatistik",
    "Audience Measurement": "İstatistik",
    "Session Replay": "İstatistik",
    "Tag Manager": "İstatistik",
    "Social - Share": "Sosyal medya",
    "Social Network": "Sosyal medya",
    "Social - Comment": "Sosyal medya",
    "Federated Login": "Giriş ve ödeme",
    "SSO": "Giriş ve ödeme",
    "Online Payment": "Giriş ve ödeme",
    "CDN": "Sayfanın çalışması için",
    "Embedded Content": "Sayfanın çalışması için",
    "Consent Management Platform": "Sayfanın çalışması için",
    "Non-Tracking": "Sayfanın çalışması için",
    "Badge": "Sayfanın çalışması için",
    "Obscure Ownership": "Sayfanın çalışması için",
}

# Gruplar önem sırasıyla: bir şirket birden çok gruba girerse ilk bulunan gösterilir.
GRUP_SIRASI = ["Reklam", "İstatistik", "Sosyal medya", "Giriş ve ödeme", "Sayfanın çalışması için", "Diğer"]


def kategori_grubu(kategoriler):
    # Kategori listesi boşsa (şirket bilinmiyorsa) grup da bilinmiyor.
    if not kategoriler:
        return "Bilinmiyor"

    # Her kategoriyi gruba çeviriyoruz; listede olmayan kategori "Diğer" olur.
    gruplar = set()
    for kategori in kategoriler:
        gruplar.add(KATEGORI_GRUPLARI.get(kategori, "Diğer"))

    # Önem sırasına göre ilk bulunan grubu veriyoruz.
    for grup in GRUP_SIRASI:
        if grup in gruplar:
            return grup
    return "Diğer"

def sirket_tablosu(istekler, site_alan_adi, liste):
    # Her şirket için alan adlarını ve kategorileri burada topluyoruz.
    sirketler = {}

    for istek in istekler:
        alan_adi = istek["alan_adi"]

        # Sitenin kendi alan adına giden istekler takipçi sayılmaz.
        if sitenin_kendisi(alan_adi, site_alan_adi):
            continue

        bilgi = takipci_bul(alan_adi, liste)
        # Şirket bilinmiyorsa (ya da listede adı boşsa) alan adının kendisini şirket adı gibi kullanıyoruz.
        sirket = bilgi["sirket"]
        if not sirket or sirket == "Bilinmiyor":
            sirket = alan_adi

        # Şirket ilk kez görülüyorsa boş bir kayıt açıyoruz.
        if sirket not in sirketler:
            sirketler[sirket] = {"alan_adlari": {}, "kategoriler": [],
                                 "istek_sayisi": 0}  # istek sayacı 0'dan başlar
            # alan_adlari artık sözlük: {adres: o adrese giden istek sayısı}

        # Adresin sayacını 1 artırıyoruz (ilk kez görülüyorsa .get ile 0'dan başlar), kategorileri ekliyoruz.
        adresler = sirketler[sirket]["alan_adlari"]
        adresler[alan_adi] = adresler.get(alan_adi, 0) + 1
        sirketler[sirket]["kategoriler"].extend(bilgi["kategoriler"])
        sirketler[sirket]["istek_sayisi"] += 1  # bu şirkete giden her istekte 1 artır

    # Sözlüğü tablo satırlarına çeviriyoruz.
    satirlar = []
    for sirket, kayit in sirketler.items():
        satirlar.append({
            "sirket": sirket,
            "grup": kategori_grubu(kayit["kategoriler"]),
            "alan_adi_sayisi": len(kayit["alan_adlari"]),
            "istek_sayisi": kayit["istek_sayisi"],  # şirkete giden toplam istek
            # Adresler en çok istek gidenden aza doğru (eşitse alfabetik): "En çok görülen alanlar" için
            "alan_adlari": sorted(kayit["alan_adlari"], key=lambda a: (-kayit["alan_adlari"][a], a)),
        })

    # Önce gruba göre (Reklam en üstte), sonra alan adı sayısı çok olan üstte.
    satirlar.sort(key=lambda s: (GRUP_SIRASI.index(s["grup"]) if s["grup"] in GRUP_SIRASI else 99,
                                 -s["alan_adi_sayisi"]))
    return satirlar

# Sitenin kendisine ait ama farklı adresli sunucular (resim/dosya sunucusu gibi).
# Bunlar üçüncü taraf takipçi değil, sitenin kendi altyapısıdır; "sitenin kendisi" sayılır.
# Anahtar: sitenin ana alan adı, değer: o siteye ait diğer alan adları.
KENDI_ALAN_ADLARI = {
    "temu.com": {"kwcdn.com"},
    "amazon.com": {"media-amazon.com", "ssl-images-amazon.com"},
    "amazon.com.tr": {"media-amazon.com", "ssl-images-amazon.com"},
    "github.com": {"githubassets.com"},
    "instagram.com": {"cdninstagram.com"},
    "mediamarkt.com.tr": {"mmst.eu", "mmsrg.com"},
    "migros.com.tr": {"migrosone.com"},
    "hurriyet.com.tr": {"hurimg.com"},
    "sozcu.com.tr": {"sozcucdn.com"},
    "milliyet.com.tr": {"milimaj.com"},
    "sabah.com.tr": {"tmgrup.com.tr"},
    "takvim.com.tr": {"tmgrup.com.tr"},
    "trthaber.com": {"trt.com.tr"},
    "turkiye.gov.tr": {"e-devlet.gov.tr"},
    "mynet.com": {"mynet.com.tr"},
    "haberturk.com": {"ciner.com.tr"},
    "hepsiburada.com": {"hepsiburada.net"},
}

def sitenin_kendisi(alan_adi, site_alan_adi):
    # İstek sitenin kendi adresine ya da kendi sunucusuna mı gidiyor?
    return alan_adi == site_alan_adi or alan_adi in KENDI_ALAN_ADLARI.get(site_alan_adi, set())

def logo_dosya_adi(sirket):
    # Şirket adından logo dosyasının adını üretir: "RTB House" → "rtb_house.png"
    return sirket.lower().replace(" ", "_") + ".png"


TAKIPCI_GRUPLARI={"Reklam","İstatistik"}

def durum_takipcileri(istekler,site_alan_adi,liste):
    takipciler=set()
    for istek in istekler:
        alan_adi = istek["alan_adi"]

        if sitenin_kendisi(alan_adi, site_alan_adi):
            continue

        bilgi=takipci_bul(alan_adi, liste)

        if kategori_grubu(bilgi["kategoriler"]) in TAKIPCI_GRUPLARI:
            takipciler.add(bilgi["sirket"])

    return takipciler


def istek_gruplari(istekler, site_alan_adi, liste):
    # Her isteği dört gruptan birine koyup sayıyoruz: "Verileriniz kime gidiyor?" halkası için.
    sayilar = {"Sitenin kendisi": 0, "Reklam şirketleri": 0, "İstatistik şirketleri": 0, "Diğer": 0}
    for istek in istekler:
        alan_adi = istek["alan_adi"]
        if sitenin_kendisi(alan_adi, site_alan_adi):  # sitenin kendi adresine giden istek
            sayilar["Sitenin kendisi"] += 1
            continue
        grup = kategori_grubu(takipci_bul(alan_adi, liste)["kategoriler"])  # şirketin ne iş yaptığı
        if grup == "Reklam":
            sayilar["Reklam şirketleri"] += 1
        elif grup == "İstatistik":
            sayilar["İstatistik şirketleri"] += 1
        else:  # CDN, sosyal medya, bilinmeyen... hepsi "Diğer"
            sayilar["Diğer"] += 1
    return sayilar



if __name__ == "__main__":

    # Dosya doğrudan çalıştırılınca ODTÜ taramasındaki isteklere bakar
    liste = tracker_radar_oku()
    with open(KOK_KLASOR / "data" / "sonuclar" / "metu.edu.tr.json", encoding="utf-8") as f:
        tarama = json.load(f)

    # set: aynı alan adı tekrar tekrar geçse de bir kere tutar
    alan_adlari = set()
    for istek in tarama["durumlar"]["izin_yok"]["istekler"]:
        alan_adlari.add(istek["alan_adi"])

    for alan_adi in sorted(alan_adlari):
        bilgi = takipci_bul(alan_adi, liste)
        print(alan_adi, "->", bilgi["sirket"], bilgi["kategoriler"])

def taraf_sayilari(istekler,site_alan_adi):
    birinci=0
    ucuncu=0
    for istek in istekler:
        if sitenin_kendisi(istek["alan_adi"], site_alan_adi):
            birinci +=1
        else:
            ucuncu +=1
    return birinci, ucuncu