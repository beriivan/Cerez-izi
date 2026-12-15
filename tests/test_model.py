import sys
from pathlib import Path

import numpy as np

# cerez_izi/ml klasörünü import edebilmek için yola ekliyoruz
sys.path.append(str(Path(__file__).parent.parent / "cerez_izi" / "ml"))

from model import (capraz_degerlendir, etiket_cevir, metrikleri_hesapla, modelleri_olustur,
                   ozellik_vektoru, sonuc_tablosu, tahmin_yap, veri_hazirla)


def ozellik_satiri(alan, site=1, istek=1, piksel=0, kimlik=0, cerez=0):
    return {"alan_adi": alan, "site_sayisi": site, "istek_sayisi": istek,
            "piksel_benzeri": piksel, "kimlik_parametresi": kimlik, "ucuncu_taraf_cerez": cerez}


def ornek_veri():
    """30 etiketli örnek: takipçiler çok sitede, kimlikli; diğerleri az sitede."""
    rng = np.random.RandomState(0)
    X, y = [], []
    for _ in range(20):
        X.append([np.log1p(rng.randint(5, 30)), np.log1p(rng.randint(20, 200)), 1, 1, 1])
        y.append(1)
    for _ in range(10):
        X.append([np.log1p(rng.randint(1, 3)), np.log1p(rng.randint(1, 10)), 0, 0, 0])
        y.append(0)
    return np.array(X), np.array(y)


def test_etiket_cevir():
    assert etiket_cevir("Reklam") == 1
    assert etiket_cevir("İstatistik") == 1
    assert etiket_cevir("Sayfanın çalışması için") == 0
    assert etiket_cevir("Bilinmiyor") is None
    assert etiket_cevir("Sosyal medya") is None
    assert etiket_cevir("Giriş ve ödeme") is None


def test_ozellik_vektoru():
    vektor = ozellik_vektoru(ozellik_satiri("a.com", site=3, istek=7, piksel=1, kimlik=0, cerez=1))
    assert len(vektor) == 5
    assert vektor[0] == np.log1p(3) and vektor[2:] == [1.0, 0.0, 1.0]


def test_veri_hazirla_etiketli_ve_etiketsiz_ayrilir():
    ozellikler = [ozellik_satiri(a) for a in ("reklam.com", "cdn.com", "bilinmeyen.com", "sosyal.com", "elle.com")]
    etiketler = [
        {"alan_adi": "reklam.com", "kategori_grubu": "Reklam"},
        {"alan_adi": "cdn.com", "kategori_grubu": "Sayfanın çalışması için"},
        {"alan_adi": "bilinmeyen.com", "kategori_grubu": "Bilinmiyor"},
        {"alan_adi": "sosyal.com", "kategori_grubu": "Sosyal medya"},
        {"alan_adi": "elle.com", "kategori_grubu": "Bilinmiyor"},
    ]
    alanlar, X, y, bilinmeyenler, X_bil = veri_hazirla(ozellikler, etiketler, elle_sifir={"elle.com"})
    assert alanlar == ["reklam.com", "cdn.com", "elle.com"]
    assert list(y) == [1, 0, 0]
    # Sosyal medya ve Bilinmiyor etiketsiz kalır
    assert bilinmeyenler == ["bilinmeyen.com", "sosyal.com"]
    assert X.shape == (3, 5) and X_bil.shape == (2, 5)


def test_veri_hazirla_elle_liste_etiketi_ezmez():
    ozellikler = [ozellik_satiri("reklam.com")]
    etiketler = [{"alan_adi": "reklam.com", "kategori_grubu": "Reklam"}]
    _, _, y, _, _ = veri_hazirla(ozellikler, etiketler, elle_sifir={"reklam.com"})
    assert list(y) == [1]


def test_metrikleri_hesapla():
    y = np.array([1, 1, 0, 0])
    tam = metrikleri_hesapla(y, np.array([1, 1, 0, 0]))
    assert tam["makro_f1"] == 1.0
    hepsi_bir = metrikleri_hesapla(y, np.ones(4, dtype=int))
    assert hepsi_bir["recall_takipci"] == 1.0 and hepsi_bir["recall_diger"] == 0.0


def test_capraz_degerlendir_ayrilabilir_veride_yuksek_skor():
    X, y = ornek_veri()
    for model in modelleri_olustur().values():
        assert capraz_degerlendir(model, X, y)["makro_f1"] >= 0.8


def test_sonuc_tablosu_temel_cizgi_ve_iki_model():
    X, y = ornek_veri()
    tablo = sonuc_tablosu(X, y)
    assert len(tablo) == 3
    assert tablo[0]["model"].startswith("Temel çizgi")
    assert {t["model"] for t in tablo[1:]} == {"Lojistik regresyon", "LightGBM"}


def test_tahmin_yap_olasiliklar_ve_alan_adlari():
    X, y = ornek_veri()
    X_bil = np.array([[np.log1p(20), np.log1p(100), 1, 1, 1], [np.log1p(1), np.log1p(2), 0, 0, 0]])
    model = modelleri_olustur()["Lojistik regresyon"]
    sonuc = tahmin_yap(model, X, y, ["reklamci.com", "cdn.com"], X_bil)
    assert [s["alan_adi"] for s in sonuc] == ["reklamci.com", "cdn.com"]
    assert sonuc[0]["tahmin"] == 1 and sonuc[1]["tahmin"] == 0
    assert 0 <= sonuc[0]["takipci_olasiligi"] <= 1
