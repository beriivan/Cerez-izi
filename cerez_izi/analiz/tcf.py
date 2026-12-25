# Çerez İzi - İzin kaydı (TCF)
# Görevi: sitenin "Kabul et" sonrası kaydettiği izinleri sade Türkçeye çevirmek.
# TCF: reklam sektörünün ortak izin standardı (IAB TCF v2.2). Ölçümde yalnızca numaralar geliyor.

AMAC_ADLARI = {
    1: "Cihazınızda bilgi saklama ve okuma",
    2: "Sınırlı veriyle reklam seçme",
    3: "Kişiselleştirilmiş reklam için profil oluşturma",
    4: "Profilinize göre reklam gösterme",
    5: "Kişiselleştirilmiş içerik için profil oluşturma",
    6: "Profilinize göre içerik gösterme",
    7: "Reklam performansını ölçme",
    8: "İçerik performansını ölçme",
    9: "Farklı kaynaklardan verileri birleştirip kitle analizi yapma",
    10: "Hizmet geliştirme",
    11: "Sınırlı veriyle içerik seçme",
}

OZEL_OZELLIK_ADLARI = {
    1: "Hassas konum verisi kullanma",
    2: "Sizi tanımak için cihaz özelliklerini tarama (parmak izi)",
}


def tcf_adlari(numaralar, adlar):
    # Numaraları adlara çevirir: [1, 2] -> ["Cihazınızda bilgi...", "Sınırlı veriyle..."]
    return [adlar.get(no, f"Bilinmeyen amaç ({no})") for no in numaralar]


def tcf_ozeti(kabul_et):
    # "Neye izin verdiniz?" bölümü için (açıklama, amaçlar, özel özellikler) döndürür.
    if not kabul_et["basarili"]:
        return "\"Kabul et\" durumu ölçülemediği için izin kaydı okunamadı.", [], []
    tcf = kabul_et.get("tcf")
    if not tcf:  # None: site bu standardı kullanmıyor
        return ("Bu sitede ortak izin standardına (IAB TCF) ait bir kayıt bulunamadı. Bu yüzden \"Kabul et\" "
                "dediğinizde neye izin verdiğinizi buradan listeleyemiyoruz."), [], []
    amaclar = tcf_adlari(tcf.get("amaclar", []), AMAC_ADLARI)
    ozellikler = tcf_adlari(tcf.get("ozel_ozellikler", []), OZEL_OZELLIK_ADLARI)
    if not amaclar and not ozellikler:
        return "İzin kaydı var ama içinde izin verilmiş bir amaç görünmüyor.", [], []
    return (f"\"Kabul et\" dediğinizde {len(amaclar)} amaç için {tcf.get('sirket_sayisi', 0)} şirkete izin veriyorsunuz.",
            amaclar, ozellikler)
