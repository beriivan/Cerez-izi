import sys
from pathlib import Path

# cerez_izi/olcum klasörünü import edebilmek için yola ekliyoruz
sys.path.append(str(Path(__file__).parent.parent / "cerez_izi" / "olcum"))

import uc_durum as uc_modulu
from uc_durum import durumu_olc, siteyi_uc_durumda_tara, uc_durumlu_json_yap

# İnternet gerektirmeyen sahte çerez penceresi (iki buton)
PENCERELI_SAYFA = "data:text/html,<title>x</title><button>Reject all</button><button>Accept all</button>"
# Hiç buton olmayan sayfa
PENCERESIZ_SAYFA = "data:text/html,<title>x</title><p>Merhaba</p>"


def test_izin_yok_tiklamaz():
    sonuc, hata = durumu_olc(PENCERELI_SAYFA, "izin_yok", bekleme_sn=0, tikla_oncesi_bekleme_sn=0)
    assert hata is None
    assert sonuc["basarili"] is True
    # izin_yok durumunda buton aranmaz, buton_yontemi alanı olmaz
    assert "buton_yontemi" not in sonuc


def test_reddet_butonu_bulunursa():
    sonuc, hata = durumu_olc(PENCERELI_SAYFA, "reddet", bekleme_sn=0, tikla_oncesi_bekleme_sn=0)
    assert hata is None
    assert sonuc["basarili"] is True
    assert sonuc["buton_yontemi"] == "metin"


def test_kabul_butonu_bulunursa():
    sonuc, hata = durumu_olc(PENCERELI_SAYFA, "kabul_et", bekleme_sn=0, tikla_oncesi_bekleme_sn=0)
    assert hata is None
    assert sonuc["basarili"] is True
    assert sonuc["buton_yontemi"] == "metin"


def test_buton_yoksa_durum_olculmez():
    # Buton bulunamazsa veri boş kalmalı, sahte 'reddet sonrası' verisi üretilmemeli
    sonuc, hata = durumu_olc(PENCERESIZ_SAYFA, "reddet", bekleme_sn=0, tikla_oncesi_bekleme_sn=0, buton_bekleme_sn=0)
    assert hata is None
    assert sonuc["basarili"] is False
    assert sonuc["buton_yontemi"] == "bulunamadi"
    assert sonuc["cerezler"] == []
    assert sonuc["istekler"] == []


def test_hatali_adres_cokmez():
    sonuc, hata = durumu_olc("http://bu-adres-yok-olmali.invalid", "izin_yok", bekleme_sn=0, tikla_oncesi_bekleme_sn=0)
    assert sonuc["basarili"] is False
    assert hata is not None


def test_uc_durumlu_json_yap():
    durumlar = {
        "izin_yok": {"basarili": True},
        "reddet": {"basarili": False},
        "kabul_et": {"basarili": True},
    }
    veri = uc_durumlu_json_yap("https://www.ornek.com.tr", durumlar, None)
    assert set(veri.keys()) == {"url", "tarih", "durumlar", "pencere", "hata"}
    assert veri["durumlar"] == durumlar
    # Kabul butonu bulunduğu için pencere bulunmuş sayılır, reddet bulunamadığı için ilk ekranda değil
    assert veri["pencere"]["bulundu"] is True
    assert veri["pencere"]["reddet_ilk_ekranda"] is False
    assert veri["hata"] is None


def test_siteyi_uc_durumda_tara(tmp_path, monkeypatch):
    # Gerçek tarayıcı açmamak için durumu_olc yerine sahte bir fonksiyon koyuyoruz
    cagrilar = []

    def sahte_durumu_olc(url, durum, bekleme_sn):
        cagrilar.append(durum)
        return {"basarili": True, "cerezler": [], "istekler": [], "izin_istekleri": [], "tcf": None}, None

    monkeypatch.setattr(uc_modulu, "durumu_olc", sahte_durumu_olc)
    dosya = siteyi_uc_durumda_tara(
        "https://www.ornek.com.tr", bekleme_sn=0, klasor=tmp_path, durumlar_arasi_bekleme_sn=0
    )
    # Üç durum sırayla ölçülmeli
    assert cagrilar == ["izin_yok", "reddet", "kabul_et"]
    assert dosya.name == "ornek.com.tr.json"
    assert dosya.exists()
