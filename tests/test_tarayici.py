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
