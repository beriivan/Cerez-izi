# Çerez İzi - Çerez analizi
# Görevi: bir çerezin kime ait olduğunu, ne işe yaradığını ve ne kadar kaldığını sade Türkçeyle söylemek.

from cerez_izi.analiz.takipci import kategori_grubu, sitenin_kendisi, takipci_bul
from cerez_izi.olcum.tarayici import alan_adi_bul

# Adından tanıdığımız yaygın çerezler: (adın başı, ne işe yarar?)
# Çerezin adı bu yazıyla BAŞLIYORSA eşleşir: "_ga" hem "_ga" hem "_ga_ABC123" için geçerli.
# Sıra önemli: ilk eşleşen alınır, o yüzden "_gat" ve "_gac" gibi uzun adlar "_ga"dan önce.
BILINEN_CEREZLER = [
    ("_gcl_", "Reklam ölçümü (Google)"),
    ("_gac_", "Reklam ölçümü (Google)"),
    ("__gads", "Reklam gösterimi (Google)"),
    ("__gpi", "Reklam gösterimi (Google)"),
    ("__eoi", "Reklam gösterimi (Google)"),
    ("_gat", "Ziyaret istatistiği (Google)"),
    ("_gid", "Ziyaret istatistiği (Google)"),
    ("_ga", "Ziyaret istatistiği (Google)"),
    ("_fbp", "Reklam hedefleme (Facebook)"),
    ("_fbc", "Reklam hedefleme (Facebook)"),
    ("_ttp", "Reklam hedefleme (TikTok)"),
    ("_tt_", "Reklam hedefleme (TikTok)"),
    ("ttcsid", "Reklam hedefleme (TikTok)"),
    ("_uet", "Reklam ölçümü (Microsoft)"),
    ("_clck", "Ziyaret istatistiği (Microsoft)"),
    ("_clsk", "Ziyaret istatistiği (Microsoft)"),
    ("_ym_", "Ziyaret istatistiği (Yandex)"),
    ("_pk_", "Ziyaret istatistiği (Matomo)"),
    ("_hj", "Ziyaret istatistiği (Hotjar)"),
    ("cto_", "Reklam hedefleme (Criteo)"),
    ("__rtbh", "Reklam hedefleme (RTB House)"),
    ("_pubcid", "Reklam kimliği"),
    ("_sharedid", "Reklam kimliği"),
    ("__cf", "Güvenlik ve sitenin çalışması (Cloudflare)"),
    ("_cfuvid", "Güvenlik ve sitenin çalışması (Cloudflare)"),
    ("cf_clearance", "Güvenlik ve sitenin çalışması (Cloudflare)"),
    ("aws-waf-token", "Güvenlik ve sitenin çalışması (Amazon)"),
    ("optanon", "Çerez tercihinizi hatırlama"),
    ("cookieconsent", "Çerez tercihinizi hatırlama"),
    ("fccdcf", "Çerez tercihinizi hatırlama"),
    ("fcnec", "Çerez tercihinizi hatırlama"),
    ("euconsent", "Çerez tercihinizi hatırlama"),
    ("phpsessid", "Oturumunuzu açık tutma"),
    ("asp.net_sessionid", "Oturumunuzu açık tutma"),
    ("jsessionid", "Oturumunuzu açık tutma"),
]

# Adını tanımıyorsak çerezin sahibi olan şirketin işine bakıyoruz.
GRUP_AMACLARI = {
    "Reklam": "Reklam ve izleme",
    "İstatistik": "Ziyaret istatistiği",
    "Sosyal medya": "Sosyal medya",
    "Giriş ve ödeme": "Giriş ve ödeme",
    "Sayfanın çalışması için": "Sitenin çalışması",
}


def cerez_ucuncu_taraf_mi(cerez, site_alan_adi):
    # Çerez başka bir şirkete mi ait? Sitenin kendi ek sunucuları (resim sunucusu gibi) başka şirket sayılmaz.
    alan_adi = alan_adi_bul("https://" + cerez["alan_adi"].lstrip("."))  # ".ads.reklam.com" -> "reklam.com"
    return cerez["ucuncu_taraf"] and not sitenin_kendisi(alan_adi, site_alan_adi)


def cerez_amaci(cerez, site_alan_adi, liste):
    # "Ne işe yarar?" sütunu: önce çerezin adına, sonra sahibi olan şirketin işine bakar.
    ad = cerez["ad"].lower()
    for baslangic, amac in BILINEN_CEREZLER:
        if ad.startswith(baslangic):
            return amac
    if not cerez_ucuncu_taraf_mi(cerez, site_alan_adi):
        return "Sitenin kendi çerezi"  # tam olarak ne için kullandığını bilmiyoruz
    alan_adi = alan_adi_bul("https://" + cerez["alan_adi"].lstrip("."))
    grup = kategori_grubu(takipci_bul(alan_adi, liste)["kategoriler"])
    return GRUP_AMACLARI.get(grup, "Bilinmiyor")


def sure_yazisi(gun):
    # Ölçümde 0 = tarayıcı kapanınca silinen ya da yarım günden kısa süren çerez
    if gun <= 0:
        return "1 günden kısa"
    return f"{gun} gün"


def cerez_satirlari(cerezler, site_alan_adi, liste):
    # Ekrandaki çerez listesinin satırlarını hazırlar.
    satirlar = []
    for cerez in cerezler:
        satirlar.append({
            "ad": cerez["ad"],
            "alan_adi": cerez["alan_adi"].lstrip("."),
            "ucuncu_taraf": cerez_ucuncu_taraf_mi(cerez, site_alan_adi),
            "sure_gun": cerez["sure_gun"],
            "amac": cerez_amaci(cerez, site_alan_adi, liste),
        })
    # Önce başka şirketlerin çerezleri, sonra alfabetik (not True = False, False önce gelir)
    satirlar.sort(key=lambda s: (not s["ucuncu_taraf"], s["alan_adi"], s["ad"]))
    return satirlar


# Grafikte gösterilen dört çerez türü
CEREZ_TURLERI = ["Reklam ve izleme", "İstatistik", "Sitenin kendisi için", "Bilinmeyen"]


def cerez_turu(amac):
    # "Ne işe yarar?" yazısını dört türden birine çevirir: "Reklam ölçümü (Google)" -> "Reklam ve izleme"
    if amac.startswith("Reklam"):
        return "Reklam ve izleme"
    if amac.startswith("Ziyaret istatistiği"):
        return "İstatistik"
    if amac in ("Bilinmiyor", "Sosyal medya"):
        return "Bilinmeyen"
    return "Sitenin kendisi için"  # oturum, güvenlik, tercih hatırlama, sitenin kendi çerezi


def cerez_turu_sayilari(cerezler, site_alan_adi, liste):
    # Her türden kaç çerez var?
    sayilar = {tur: 0 for tur in CEREZ_TURLERI}  # hepsi 0'dan başlar
    for cerez in cerezler:
        sayilar[cerez_turu(cerez_amaci(cerez, site_alan_adi, liste))] += 1
    return sayilar
