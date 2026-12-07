import json
import sys
from pathlib import Path
from cerez_izi.analiz.panel import site_ozeti, tum_siteler_ozeti, panel_kartlari,yuzde_hesapla,kategorileri_oku,kategori_ozeti
# Proje kökünü yola ekliyoruz ki cerez_izi paketini import edebilelim
sys.path.append(str(Path(__file__).resolve().parent.parent))

from cerez_izi.analiz.panel import site_ozeti, tum_siteler_ozeti


def test_site_ozeti_olculen_site():
    # sahte liste:ads.google.com ->Google
    liste = {"ads.google.com": {"sirket": "Google", "kategoriler": ["Advertising"]}}


    tarama = {
        "url": "https://www.ornek.com",
        "durumlar": {
            "izin_yok": {"basarili": True,
                         "istekler": [{"alan_adi": "ads.google.com", "parametreler": {}, "govde_parametreleri": {}}, ]},
            "reddet": {"basarili": False, "istekler": []},
            "kabul_et": {"basarili": False, "istekler": []},
        },
    }
    ozet = site_ozeti(tarama, liste)
    # "İzin yok"ta 1 şirket (Google), diğer durumlar ölçülemedi (None), not E.
    assert ozet == {"site": "ornek.com", "izin_yok": 1, "reddet": None, "kabul_et": None, "not": "E","ucuncu_taraf":1}


def test_site_ozeti_olculemeyen_site():
    # Hiçbir durum ölçülemediyse sayılar None, not "—" olur.
    tarama = {
        "url": "https://www.ornek.com",
        "durumlar": {
            "izin_yok": {"basarili": False, "istekler": []},
            "reddet": {"basarili": False, "istekler": []},
            "kabul_et": {"basarili": False, "istekler": []},
        },
    }
    ozet = site_ozeti(tarama, {})
    assert ozet["izin_yok"] is None
    assert ozet["not"] == "—"


def test_tum_siteler_ozeti(tmp_path):
    # Hiçbir durumu ölçülememiş basit bir tarama; iki farklı site için dosya yazıyoruz.
    durumlar = {
        "izin_yok": {"basarili": False, "istekler": []},
        "reddet": {"basarili": False, "istekler": []},
        "kabul_et": {"basarili": False, "istekler": []},
    }
    for ad in ("a.com", "b.com"):
        tarama = {"url": f"https://www.{ad}", "durumlar": durumlar}
        with open(tmp_path / f"{ad}.json", "w", encoding="utf-8") as f:
            json.dump(tarama, f)

    ozetler = tum_siteler_ozeti(tmp_path, {})
    # İki dosya var, alfabetik sırayla a.com ve b.com gelir.
    assert len(ozetler) == 2
    assert ozetler[0]["site"] == "a.com"
    assert ozetler[1]["site"] == "b.com"

def test_panel_kartlari():
    # Üç site: biri takipli, biri temiz, biri ölçülememiş.
    ozetler = [
        {"site": "a.com", "izin_yok": 4, "reddet": 2, "kabul_et": 5, "not": "E"},
        {"site": "b.com", "izin_yok": 0, "reddet": None, "kabul_et": None, "not": "A"},
        {"site": "c.com", "izin_yok": None, "reddet": None, "kabul_et": None, "not": "—"},
    ]
    kart = panel_kartlari(ozetler)
    # Ölçülen 2 site (c.com sayılmaz), bunlardan 1'i takipli.
    assert kart["olculen_site"] == 2
    assert kart["takipli_site"] == 1
    # Reddet sadece a.com'da ölçülmüş ve orada da takip var.
    assert kart["reddet_olculen_site"] == 1
    assert kart["reddet_takipli_site"] == 1
    # Ortalama: (4 + 0) / 2 = 2.0
    assert kart["ortalama_sirket"] == 2.0

def test_panel_kartlari_ucuncu_taraf():
    ozetler=[{"izin_yok":0,"reddet":None,"ucuncu_taraf":3},
             {"izin_yok": 0, "reddet": None, "ucuncu_taraf": 0},
             ]
    kart=panel_kartlari(ozetler)
    assert kart["ucuncu_tarafli_site"] == 1







def test_panel_kartlari_bos_liste():
    # Hiç site yoksa sayılar 0 olur, 0'a bölme hatası vermez.
    kart = panel_kartlari([])
    assert kart["olculen_site"] == 0
    assert kart["ortalama_sirket"] == 0



def test_yuzde_hesapla():
    # 22 / 28 = %78.57 -> yuvarlanınca 79
    assert yuzde_hesapla(22, 28) == 79
    assert yuzde_hesapla(9, 9) == 100
    # Bütün 0 ise hata vermez, 0 döner.
    assert yuzde_hesapla(0, 0) == 0

def test_kategorileri_oku(tmp_path):
    # Geçici bir CSV yazıyoruz (gerçek siteler.csv ile aynı sütunlar).
    csv_yolu = tmp_path / "siteler.csv"
    csv_yolu.write_text(
        "url,kategori,tur\n"
        "https://www.ornek.com.tr,haber,ozel\n"
        "https://www.banka.com,bankacilik,ozel\n",
        encoding="utf-8",
    )
    kategoriler = kategorileri_oku(csv_yolu)
    # "www." ve "https://" atılır, sadece alan adı anahtar olur.
    assert kategoriler == {"ornek.com.tr": "haber", "banka.com": "bankacilik"}


def test_kategori_ozeti():
    # İki haber sitesi (biri takipli), bir kamu sitesi ölçülememiş.
    ozetler = [
        {"site": "a.com", "izin_yok": 3, "reddet": None, "kabul_et": None, "not": "E"},
        {"site": "b.com", "izin_yok": 0, "reddet": None, "kabul_et": None, "not": "A"},
        {"site": "c.gov", "izin_yok": None, "reddet": None, "kabul_et": None, "not": "—"},
    ]
    kategoriler = {"a.com": "haber", "b.com": "haber", "c.gov": "kamu"}
    sonuc = kategori_ozeti(ozetler, kategoriler)
    # Haber: 2 ölçülen, 1 takipli. Kamu: ölçülemediği için 0 ölçülen.
    assert sonuc["haber"] == {"olculen": 2, "takipli": 1}
    assert sonuc["kamu"] == {"olculen": 0, "takipli": 0}


def test_site_ozeti_cdn_takipci_sayilmaz():
    liste = {"cdn.com": {"sirket": "CdnAS", "kategoriler": ["CDN"]}}
    tarama = {
        "url": "https://www.ornek.com",
        "durumlar": {
            "izin_yok": {"basarili": True, "istekler": [{"alan_adi": "cdn.com"}]},
            "reddet": {"basarili": False, "istekler": []},
            "kabul_et": {"basarili": False, "istekler": []},
        },
    }
    ozet = site_ozeti(tarama, liste)
    # CDN takipçi değil (0) ama üçüncü taraf (1), not A.
    assert ozet["izin_yok"] == 0
    assert ozet["ucuncu_taraf"] == 1
    assert ozet["not"] == "A"