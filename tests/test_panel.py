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


def durum_yap(istek_sayisi, basarili=True):
    # Test için sahte bir durum: istenen sayıda, sitenin kendisine giden istek
    istek = {"alan_adi": "ornek.com", "parametreler": {}, "govde_parametreleri": {}}
    return {"basarili": basarili, "istekler": [istek] * istek_sayisi}


def test_az_istekleri_isaretle():
    from cerez_izi.analiz.panel import az_istekleri_isaretle
    tarama = {"url": "https://ornek.com", "durumlar": {
        "izin_yok": durum_yap(3), "reddet": durum_yap(20), "kabul_et": durum_yap(0, basarili=False)}}
    durumlar = az_istekleri_isaretle(tarama)["durumlar"]
    assert durumlar["izin_yok"]["basarili"] is False and durumlar["izin_yok"]["az_istek"] is True
    assert durumlar["reddet"]["basarili"] is True  # 20 istek var, normal ölçülmüş
    assert "az_istek" not in durumlar["kabul_et"]  # zaten ölçülememişti


def test_olcum_uyarisi():
    from cerez_izi.analiz.panel import az_istekleri_isaretle, olcum_uyarisi
    durumlar = {"izin_yok": durum_yap(50), "reddet": durum_yap(0, False), "kabul_et": durum_yap(0, False)}
    tarama = {"durumlar": durumlar, "pencere": {"pencere_turu": "yok"}}
    assert "penceresi görülmedi" in olcum_uyarisi(tarama, "kabul_et", "Kabul et")
    tarama["pencere"]["pencere_turu"] = "bilgilendirme"
    assert "butonu bulunamadı" in olcum_uyarisi(tarama, "reddet", "Reddet")
    durumlar["izin_yok"] = durum_yap(3)
    assert "engellemiş olabilir" in olcum_uyarisi(az_istekleri_isaretle(tarama), "izin_yok", "Hiçbir şey yapmadan")


def test_tum_siteler_ozeti_yalniz_listedekiler(tmp_path):
    for ad, sayi in (("a.com", 20), ("b.com", 20), ("engelli.com", 2)):
        tarama = {"url": f"https://{ad}", "durumlar": {
            "izin_yok": durum_yap(sayi), "reddet": durum_yap(0, False), "kabul_et": durum_yap(0, False)}}
        (tmp_path / f"{ad}.json").write_text(json.dumps(tarama), encoding="utf-8")
    ozetler = tum_siteler_ozeti(tmp_path, {}, {"a.com", "engelli.com"})
    assert [o["site"] for o in ozetler] == ["a.com", "engelli.com"]  # b.com listede yok
    assert ozetler[1]["not"] == "—"  # neredeyse hiç yüklenmeyen site not almaz


def test_kime_gidiyor():
    from cerez_izi.analiz.panel import kime_gidiyor
    liste = {"ads.com": {"sirket": "A", "kategoriler": ["Advertising"]},
             "olcum.com": {"sirket": "B", "kategoriler": ["Analytics"]},
             "cdn.com": {"sirket": "C", "kategoriler": ["CDN"]}}
    istekler = [{"alan_adi": a} for a in ("ornek.com", "ads.com", "ads.com", "olcum.com", "cdn.com", "yok.com")]
    assert kime_gidiyor(istekler, "ornek.com", liste) == {
        "Sitenin kendisi": 1, "Reklam şirketleri": 2, "İstatistik şirketleri": 1,
        "Diğer şirketler": 1, "Bilinmeyen": 1}


def test_tum_sitelerde_kime_gidiyor(tmp_path):
    from cerez_izi.analiz.panel import tum_sitelerde_kime_gidiyor
    for ad, sayi in (("ornek.com", 20), ("engelli.com", 2), ("deneme.com", 20)):
        tarama = {"url": f"https://{ad}", "durumlar": {
            "izin_yok": durum_yap(sayi), "reddet": durum_yap(0, False), "kabul_et": durum_yap(0, False)}}
        (tmp_path / f"{ad}.json").write_text(json.dumps(tarama), encoding="utf-8")
    toplam = tum_sitelerde_kime_gidiyor(tmp_path, {}, {"ornek.com", "engelli.com"})
    assert sum(toplam.values()) == 20  # engelli site ve listede olmayan site sayılmadı
    assert toplam["Sitenin kendisi"] == 20
