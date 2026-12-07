from cerez_izi.ml.etiketler import alan_adlarini_etiketle  # test edeceğimiz fonksiyon


def test_alan_adlarini_etiketle():  # test fonksiyonunun adı "test_" ile başlar
    # uydurma küçük bir liste: içinde tek bir reklam adresi var
    liste = {"reklam.com": {"sirket": "ReklamAS", "kategoriler": ["Advertising"]}}
    satirlar = alan_adlarini_etiketle(["reklam.com", "yok.com"], liste)  # biri listede, biri değil
    # assert: "bu doğru olmalı, değilse hata ver"
    assert satirlar[0] == {"alan_adi": "reklam.com", "sirket": "ReklamAS", "kategori_grubu": "Reklam"}
    assert satirlar[1]["kategori_grubu"] == "Bilinmiyor"  # listede olmayan "Bilinmiyor" olmalı
