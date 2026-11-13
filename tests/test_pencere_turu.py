import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

# cerez_izi/olcum klasörünü import edebilmek için yola ekliyoruz
sys.path.append(str(Path(__file__).parent.parent / "cerez_izi" / "olcum"))

from pencere_turu import bilgilendirme_var_mi, pencere_turu_bul
from uc_durum import uc_durumlu_json_yap


def test_sayfa_acilmadiysa_bulunamadi():
    assert pencere_turu_bul(False, False, False, False) == "bulunamadi"


def test_reddet_varsa_secenekli():
    assert pencere_turu_bul(True, True, True, True) == "secenekli"
    assert pencere_turu_bul(True, True, False, False) == "secenekli"


def test_sadece_kabul_veya_bant_varsa_bilgilendirme():
    assert pencere_turu_bul(True, False, True, False) == "bilgilendirme"
    assert pencere_turu_bul(True, False, False, True) == "bilgilendirme"


def test_hicbir_sey_yoksa_yok():
    assert pencere_turu_bul(True, False, False, False) == "yok"


def sayfada_ara(html):
    with sync_playwright() as p:
        tarayici = p.chromium.launch(headless=True)
        sayfa = tarayici.new_context().new_page()
        sayfa.set_content(html)
        sonuc = bilgilendirme_var_mi(sayfa)
        tarayici.close()
    return sonuc


def test_ekrana_yapisik_cerez_bandi_bulunur():
    html = ("<body><p>Haber metni</p><div style='position:fixed;bottom:0'>"
            "<p>Sitemizde kullanılan çerezlerle ilgili bilgi almak için lütfen tıklayınız.</p></div></body>")
    assert sayfada_ara(html) is True


def test_class_adinda_cookie_gecen_kutu_bulunur():
    html = ("<body><div class='cookie-message'>"
            "<p>Çerezleri reddetmek istiyorsanız detaylı bilgi için tıklayınız. OKUDUM</p></div></body>")
    assert sayfada_ara(html) is True


def test_altbilgideki_cerez_baglantisi_sayilmaz():
    html = "<body><p>Haber</p><footer><a href='#'>Çerez Politikası</a></footer></body>"
    assert sayfada_ara(html) is False


def test_haber_metnindeki_cerez_kelimesi_sayilmaz():
    html = ("<body><p>Bu uzun haber metninde çerez kelimesi geçiyor ve bu cümle yeterince uzun bir paragraf "
            "olsa da ekrana yapışık bir kutu değildir.</p></body>")
    assert sayfada_ara(html) is False


def test_json_pencere_turu_yazilir():
    durumlar = {
        "izin_yok": {"basarili": True},
        "reddet": {"basarili": False},
        "kabul_et": {"basarili": True},
    }
    veri = uc_durumlu_json_yap("https://ornek.com", durumlar, None)
    assert veri["pencere"]["pencere_turu"] == "bilgilendirme"
    # Sayfa hiç açılmadıysa bulunamadi
    durumlar["izin_yok"]["basarili"] = False
    veri = uc_durumlu_json_yap("https://ornek.com", durumlar, "zaman asimi")
    assert veri["pencere"]["pencere_turu"] == "bulunamadi"

def test_cumlenin_icinde_cerez_baglantisi_olan_bant_bulunur():
     # Sözcü benzeri: cümle bir bantta, "çerezlerle" kelimesi cümlenin içinde bir bağlantı
     html = ("<body><p>Haber</p><div class='cookie-message-content' style='position:fixed;bottom:0'>"
            "Sitemizde kullanılan <a href='#'>çerezlerle</a> ilgili bilgi almak için lütfen tıklayınız."
            "</div></body>")
     assert sayfada_ara(html) is True
