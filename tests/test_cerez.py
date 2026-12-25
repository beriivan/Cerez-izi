from cerez_izi.analiz.cerez import cerez_amaci, cerez_satirlari, cerez_ucuncu_taraf_mi, sure_yazisi

LISTE = {"reklam.com": {"sirket": "R", "kategoriler": ["Advertising"]}}


def cerez_yap(ad, alan_adi, ucuncu, gun=30):
    return {"ad": ad, "alan_adi": alan_adi, "ucuncu_taraf": ucuncu, "sure_gun": gun}


def test_cerez_ucuncu_taraf_mi():
    assert cerez_ucuncu_taraf_mi(cerez_yap("x", ".ads.reklam.com", True), "ornek.com") is True
    assert cerez_ucuncu_taraf_mi(cerez_yap("x", "www.ornek.com", False), "ornek.com") is False
    # hurimg.com Hürriyet'in kendi sunucusu, başka şirket sayılmaz
    assert cerez_ucuncu_taraf_mi(cerez_yap("x", ".hurimg.com", True), "hurriyet.com.tr") is False


def test_cerez_amaci():
    assert cerez_amaci(cerez_yap("_ga_ABC", "ornek.com", False), "ornek.com", LISTE) == "Ziyaret istatistiği (Google)"
    assert cerez_amaci(cerez_yap("_gac_1", "ornek.com", False), "ornek.com", LISTE) == "Reklam ölçümü (Google)"
    assert cerez_amaci(cerez_yap("OptanonConsent", "ornek.com", False), "ornek.com", LISTE) == "Çerez tercihinizi hatırlama"
    assert cerez_amaci(cerez_yap("abc", "ornek.com", False), "ornek.com", LISTE) == "Sitenin kendi çerezi"
    assert cerez_amaci(cerez_yap("abc", ".reklam.com", True), "ornek.com", LISTE) == "Reklam ve izleme"
    assert cerez_amaci(cerez_yap("abc", ".yok.com", True), "ornek.com", LISTE) == "Bilinmiyor"


def test_sure_yazisi():
    assert sure_yazisi(0) == "1 günden kısa"
    assert sure_yazisi(365) == "365 gün"


def test_cerez_satirlari():
    satirlar = cerez_satirlari([cerez_yap("a", ".ornek.com", False), cerez_yap("b", ".reklam.com", True)], "ornek.com", LISTE)
    assert [s["ad"] for s in satirlar] == ["b", "a"]  # başka şirketin çerezi üstte
    assert satirlar[0]["alan_adi"] == "reklam.com"  # baştaki nokta atıldı


def test_cerez_turu():
    from cerez_izi.analiz.cerez import cerez_turu
    assert cerez_turu("Reklam ölçümü (Google)") == "Reklam ve izleme"
    assert cerez_turu("Ziyaret istatistiği (Yandex)") == "İstatistik"
    assert cerez_turu("Oturumunuzu açık tutma") == "Sitenin kendisi için"
    assert cerez_turu("Bilinmiyor") == "Bilinmeyen"


def test_cerez_turu_sayilari():
    from cerez_izi.analiz.cerez import cerez_turu_sayilari
    cerezler = [cerez_yap("_ga", "ornek.com", False), cerez_yap("a", ".reklam.com", True), cerez_yap("b", ".yok.com", True)]
    assert cerez_turu_sayilari(cerezler, "ornek.com", LISTE) == {
        "Reklam ve izleme": 1, "İstatistik": 1, "Sitenin kendisi için": 0, "Bilinmeyen": 1}
