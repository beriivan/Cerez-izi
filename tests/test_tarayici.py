import sys
import time
from pathlib import Path
from types import SimpleNamespace

# cerez_izi/olcum klasörünü import edebilmek için yola ekliyoruz
sys.path.append(str(Path(__file__).parent.parent / "cerez_izi" / "olcum"))

from tarayici import alan_adi_bul, cerezleri_oku, istegi_cevir, siteyi_ac, ucuncu_taraf_mi


def test_alan_adi_bul():
    # Alt alan adı atılır, ana alan adı kalır
    assert alan_adi_bul("https://px.reklam.com/p?id=1") == "reklam.com"
    # Çerez alan adlarının başındaki nokta atılır
    assert alan_adi_bul(".reklam.com") == "reklam.com"
    # .edu.tr gibi iki parçalı uzantılar doğru ele alınır
    assert alan_adi_bul("https://www.metu.edu.tr") == "metu.edu.tr"


def test_ucuncu_taraf_mi():
    site = "https://www.metu.edu.tr"
    assert ucuncu_taraf_mi(".metu.edu.tr", site) is False
    assert ucuncu_taraf_mi(".twitter.com", site) is True


def test_cerezleri_oku():
    # Gerçek tarayıcı açmadan, sahte bir oturum nesnesiyle deniyoruz
    sahte_cerezler = [
        {"name": "oturum", "domain": ".metu.edu.tr", "expires": -1},
        {"name": "takip", "domain": ".reklam.com", "expires": time.time() + 10 * 86400 + 100},
    ]
    sahte_baglam = SimpleNamespace(cookies=lambda: sahte_cerezler)

    sonuc = cerezleri_oku(sahte_baglam, "https://www.metu.edu.tr")

    assert sonuc[0] == {"ad": "oturum", "alan_adi": ".metu.edu.tr", "ucuncu_taraf": False, "sure_gun": 0}
    assert sonuc[1]["ucuncu_taraf"] is True
    assert sonuc[1]["sure_gun"] == 10


def test_istegi_cevir():
    # CLAUDE.md bölüm 5'teki örnek isteğin aynısını üretmeli
    istek = istegi_cevir(
        "https://px.reklam.com/p?uid=a81f&dl=https%3A%2F%2Fornek.com.tr%2Fhaber",
        "image",
        "GET",
        "1.2.3.4",
        "https://ornek.com.tr/haber",
    )
    assert istek["alan_adi"] == "reklam.com"
    assert istek["ip"] == "1.2.3.4"
    assert istek["tur"] == "image"
    assert istek["yontem"] == "GET"
    assert istek["parametreler"] == {"uid": "a81f", "dl": "https://ornek.com.tr/haber"}
    assert istek["govde_parametreleri"] == {}
    assert istek["referrer"] == "https://ornek.com.tr/haber"


def test_istegi_cevir_parametresiz():
    # Adreste '?' yoksa parametreler boş sözlük olmalı, referrer yoksa None kalmalı
    istek = istegi_cevir("https://cdn.ornek.com/logo.png", "image", "GET", None, None)
    assert istek["parametreler"] == {}
    assert istek["referrer"] is None
    assert istek["ip"] is None


def test_siteyi_ac_basarili():
    # İnternet gerektirmeyen küçük bir sayfa; beklemeyi 0 yapıyoruz ki test hızlı olsun
    url = "data:text/html,<title>Deneme Sayfasi</title>"
    sonuc = siteyi_ac(url, bekleme_sn=0)
    assert sonuc["basarili"] is True
    assert sonuc["baslik"] == "Deneme Sayfasi"
    assert sonuc["cerezler"] == []
    # data: adresleri internete çıkmadığı için istek listesi boş kalmalı
    assert sonuc["istekler"] == []


def test_siteyi_ac_hatali_adres():
    # Var olmayan adres: program çökmemeli, hatayı sonuca yazmalı
    sonuc = siteyi_ac("http://bu-adres-yok-olmali.invalid", bekleme_sn=0)
    assert sonuc["basarili"] is False
    assert sonuc["hata"] is not None 

import json

import tarayici as tarayici_modulu
from tarayici import bos_durum, json_kaydet, siteyi_tara, sonucu_json_yap


def test_bos_durum():
    durum = bos_durum()
    assert durum["basarili"] is False
    assert durum["cerezler"] == []
    assert durum["istekler"] == []
    assert durum["tcf"] is None


def test_sonucu_json_yap():
    sonuc = {
        "url": "https://www.ornek.com.tr",
        "basarili": True,
        "baslik": "Ornek",
        "cerezler": [{"ad": "a"}],
        "istekler": [{"url": "u"}],
        "hata": None,
    }
    veri = sonucu_json_yap(sonuc)
    # CLAUDE.md bölüm 5'teki üst düzey alanların hepsi olmalı
    assert set(veri.keys()) == {"url", "tarih", "durumlar", "pencere", "hata"}
    assert veri["url"] == "https://www.ornek.com.tr"
    assert veri["durumlar"]["izin_yok"]["basarili"] is True
    assert veri["durumlar"]["izin_yok"]["cerezler"] == [{"ad": "a"}]
    assert veri["durumlar"]["izin_yok"]["istekler"] == [{"url": "u"}]
    # Faz 1'de reddet ve kabul_et boş kalır
    assert veri["durumlar"]["reddet"]["basarili"] is False
    assert veri["durumlar"]["kabul_et"]["istekler"] == []
    assert veri["hata"] is None


def test_json_kaydet(tmp_path):
    # tmp_path: pytest'in verdiği geçici klasör, test bitince silinir
    veri = {"url": "https://www.ornek.com.tr", "not": "Türkçe çğışö"}
    dosya = json_kaydet(veri, klasor=tmp_path / "alt")
    assert dosya.name == "ornek.com.tr.json"
    with open(dosya, encoding="utf-8") as f:
        assert json.load(f) == veri


def test_siteyi_tara(tmp_path, monkeypatch):
    # Gerçek siteye gitmemek için siteyi_ac yerine sahte bir fonksiyon koyuyoruz
    def sahte_siteyi_ac(url, bekleme_sn):
        return {"url": url, "basarili": True, "baslik": "X", "cerezler": [], "istekler": [], "hata": None}

    monkeypatch.setattr(tarayici_modulu, "siteyi_ac", sahte_siteyi_ac)
    dosya = siteyi_tara("https://www.ornek.com.tr", bekleme_sn=0, klasor=tmp_path)
    assert dosya.name == "ornek.com.tr.json"
    assert dosya.exists()


from tarayici import govde_parametreleri_bul


def test_govde_json():
    govde = '{"uid": "a1", "sayfa": "https://x.com", "sayi": 5}'
    # Sayı gibi metin olmayan değerler metne çevrilir
    assert govde_parametreleri_bul(govde) == {"uid": "a1", "sayfa": "https://x.com", "sayi": "5"}


def test_govde_form():
    assert govde_parametreleri_bul("a=1&b=2") == {"a": "1", "b": "2"}


def test_govde_liste():
    # Toplu gönderimlerde ilk kaydın anahtarları alınır
    assert govde_parametreleri_bul('[{"id": "z"}, {"id": "y"}]') == {"id": "z"}


def test_govde_bos():
    assert govde_parametreleri_bul(None) == {}
    assert govde_parametreleri_bul("") == {}


def test_govde_uzun_deger_kisalir():
    govde = '{"k": "' + "x" * 500 + '"}'
    assert len(govde_parametreleri_bul(govde)["k"]) == 200


def test_govde_anlamsiz_metin():
    # JSON da form da değilse çökmemeli, boş sözlük dönmeli
    assert govde_parametreleri_bul("merhaba") == {}


def test_istegi_cevir_govdeli():
    istek = istegi_cevir("https://px.reklam.com/c", "xhr", "POST", "1.2.3.4", None, '{"em": "abc"}')
    assert istek["govde_parametreleri"] == {"em": "abc"}


from tarayici import ic_json_ac


def test_ic_json_ac():
    assert ic_json_ac('{"uid": "a"}') == {"uid": "a"}
    # Listede ilk kaydın anahtarları alınır
    assert ic_json_ac('[{"id": "z"}, {"id": "y"}]') == {"id": "z"}
    # JSON olmayan, boş ya da sayı olan değerler açılmaz
    assert ic_json_ac("tr") is None
    assert ic_json_ac("132") is None
    assert ic_json_ac("{}") is None
    assert ic_json_ac("{bozuk json") is None
    assert ic_json_ac(5) is None


def test_govde_ic_ice_json_acilir():
    # Milliyet'te görülen biçim: değeri JSON metni olan anahtarlar
    govde = '{"ids": "{\\"uid\\": \\"a1\\", \\"sid\\": \\"s9\\"}", "cfgV": "132", "tz": "10800"}'
    sonuc = govde_parametreleri_bul(govde)
    assert sonuc["ids.uid"] == "a1"
    assert sonuc["ids.sid"] == "s9"
    assert sonuc["cfgV"] == "132"
    # Açılan anahtarın kendisi (ids) ayrıca kalmaz
    assert "ids" not in sonuc


def test_govde_form_icinde_json():
    govde = "events=%5B%7B%22code%22%3A%22n%3Avst%22%7D%5D&tz=10800"
    sonuc = govde_parametreleri_bul(govde)
    assert sonuc["events.code"] == "n:vst"
    assert sonuc["tz"] == "10800"
