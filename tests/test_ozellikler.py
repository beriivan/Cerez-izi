import sys
from pathlib import Path

# cerez_izi/ml klasörünü import edebilmek için yola ekliyoruz
sys.path.append(str(Path(__file__).parent.parent / "cerez_izi" / "ml"))

from ozellikler import alan_adi_ozellikleri, istek_kimlik_iceriyor_mu, kimlik_benzeri_mi


def istek(alan, tur="script", parametreler=None, govde=None):
    return {"url": "https://%s/x" % alan, "alan_adi": alan, "tur": tur,
            "parametreler": parametreler or {}, "govde_parametreleri": govde or {}}


def durum(istekler=(), cerezler=()):
    return {"basarili": True, "istekler": list(istekler), "cerezler": list(cerezler)}


def site(url, izin_yok=None, reddet=None, kabul_et=None):
    return {"url": url, "durumlar": {
        "izin_yok": izin_yok or durum(), "reddet": reddet or durum(), "kabul_et": kabul_et or durum()}}


def test_kimlik_benzeri_mi():
    assert kimlik_benzeri_mi("a81f3c9d0b7e4412")
    assert not kimlik_benzeri_mi("tr")
    # Uzun ama rakam içermeyen kelime kimlik sayılmaz
    assert not kimlik_benzeri_mi("abcdefghijklmnopqrst")


def test_istek_kimlik_iceriyor_mu_url_ve_govde():
    assert istek_kimlik_iceriyor_mu(istek("a.com", parametreler={"uid": "a81f3c9d0b7e4412"}))
    assert istek_kimlik_iceriyor_mu(istek("a.com", govde={"ids.uid": "a81f3c9d0b7e4412"}))
    assert not istek_kimlik_iceriyor_mu(istek("a.com", parametreler={"dil": "tr"}))


def test_sitenin_kendi_istekleri_sayilmaz():
    veri = site("https://www.ornek.com", izin_yok=durum([istek("ornek.com"), istek("reklam.com")]))
    ozellik = alan_adi_ozellikleri([veri])
    assert "ornek.com" not in ozellik
    assert ozellik["reklam.com"]["istek_sayisi"] == 1


def test_site_sayisi_ve_istek_sayisi_durumlar_birlikte_sayilir():
    a = site("https://www.a.com", izin_yok=durum([istek("reklam.com")]), kabul_et=durum([istek("reklam.com")]))
    b = site("https://www.b.com", izin_yok=durum([istek("reklam.com")]))
    ozellik = alan_adi_ozellikleri([a, b])["reklam.com"]
    assert ozellik["site_sayisi"] == 2
    assert ozellik["istek_sayisi"] == 3


def test_piksel_benzeri_sadece_gorsel_ve_parametreliyse():
    parametreli = site("https://www.a.com", izin_yok=durum([istek("p.com", "image", {"e": "1"})]))
    parametresiz = site("https://www.a.com", izin_yok=durum([istek("q.com", "image")]))
    betik = site("https://www.a.com", izin_yok=durum([istek("r.com", "script", {"e": "1"})]))
    ozellik = alan_adi_ozellikleri([parametreli, parametresiz, betik])
    assert ozellik["p.com"]["piksel_benzeri"] == 1
    assert ozellik["q.com"]["piksel_benzeri"] == 0
    assert ozellik["r.com"]["piksel_benzeri"] == 0


def test_ucuncu_taraf_cerez_ve_nokta_ile_baslayan_alan_adi():
    cerezler = [{"ad": "id", "alan_adi": ".reklam.com", "ucuncu_taraf": True, "sure_gun": 365},
                {"ad": "oturum", "alan_adi": "www.a.com", "ucuncu_taraf": False, "sure_gun": 0}]
    veri = site("https://www.a.com", izin_yok=durum([istek("reklam.com")], cerezler))
    ozellik = alan_adi_ozellikleri([veri])
    assert ozellik["reklam.com"]["ucuncu_taraf_cerez"] == 1
    assert "a.com" not in ozellik


def test_jsonlari_oku_ve_csv_yaz(tmp_path):
    import csv
    import json

    from ozellikler import jsonlari_oku, ozellikleri_csv_yaz

    veri = site("https://www.a.com", izin_yok=durum([istek("reklam.com"), istek("cdn.com")]))
    with open(tmp_path / "a.com.json", "w", encoding="utf-8") as f:
        json.dump(veri, f)
    # Tarama sonucu olmayan dosyalar atlanır
    with open(tmp_path / "baska.json", "w", encoding="utf-8") as f:
        json.dump({"x": 1}, f)
    (tmp_path / "ozet.csv").write_text("a,b", encoding="utf-8")

    veriler = jsonlari_oku(tmp_path)
    assert len(veriler) == 1

    dosya = tmp_path / "cikti" / "ozellikler.csv"
    ozellikleri_csv_yaz(alan_adi_ozellikleri(veriler), dosya)
    with open(dosya, encoding="utf-8-sig", newline="") as f:
        satirlar = list(csv.DictReader(f))
    assert [s["alan_adi"] for s in satirlar] == ["cdn.com", "reklam.com"]
    assert satirlar[0]["istek_sayisi"] == "1"
