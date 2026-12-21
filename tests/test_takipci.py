import json
import sys
from pathlib import Path

# Proje kökünü yola ekliyoruz ki cerez_izi paketini import edebilelim
sys.path.append(str(Path(__file__).resolve().parent.parent))

from cerez_izi.analiz.takipci import takipci_bul, tracker_radar_oku,durum_sirketleri,kategori_grubu,sirket_tablosu,durum_takipcileri

import json
import sys
from pathlib import Path

# Proje kökünü yola ekliyoruz ki cerez_izi paketini import edebilelim
sys.path.append(str(Path(__file__).resolve().parent.parent))

from cerez_izi.analiz.takipci import takipci_bul, tracker_radar_oku


def test_tracker_radar_oku(tmp_path):
    # tmp_path: pytest'in verdiği geçici klasör, test bitince silinir
    ornek = {
        "domain": "reklam.com",
        "owner": {"name": "Reklam Ltd", "displayName": "Reklam"},
        "categories": ["Advertising"],
    }
    (tmp_path / "reklam.com.json").write_text(json.dumps(ornek), encoding="utf-8")

    liste = tracker_radar_oku(tmp_path)

    assert liste["reklam.com"] == {"sirket": "Reklam", "kategoriler": ["Advertising"]}


def test_takipci_bul():
    liste = {"reklam.com": {"sirket": "Reklam", "kategoriler": ["Advertising"]}}
    # Bulunan alan adı
    assert takipci_bul("reklam.com", liste)["sirket"] == "Reklam"
    # Büyük harf ve baştaki nokta sorun olmamalı
    assert takipci_bul(".Reklam.com", liste)["sirket"] == "Reklam"
    # Listede olmayan alan adı
    assert takipci_bul(
        "yok-boyle-site.com", liste) == {"sirket": "Bilinmiyor", "kategoriler": []}


def test_durum_sirketleri():
    liste={
        "reklam.com":{"sirket":"Reklam","kategoriler":[]},
        "reklam2.com": {"sirket": "Reklam", "kategoriler": []},
    }
    istekler = [
        {"alan_adi": "reklam.com"},
        {"alan_adi": "reklam2.com"},
        {"alan_adi": "ornek.com.tr"},
        {"alan_adi": "bilinmeyen.com"},]
    assert durum_sirketleri(istekler, "ornek.com.tr", liste) == {"Reklam", "bilinmeyen.com"}

def test_kategori_grubu_onem_sirasi():
    # Reklam ve CDN birlikteyse daha önemli olan "Reklam" gösterilir.
    assert kategori_grubu(["Advertising", "CDN"]) == "Reklam"
    # Tek kategori kendi grubuna çevrilir.
    assert kategori_grubu(["Social Network"]) == "Sosyal medya"
    assert kategori_grubu(["CDN"]) == "Sayfanın çalışması için"


def test_kategori_grubu_bilinmeyenler():
    # Kategori listesi boşsa grup bilinmiyor.
    assert kategori_grubu([]) == "Bilinmiyor"
    # Sözlükte olmayan kategori "Diğer" olur.
    assert kategori_grubu(["Yeni Bir Kategori"]) == "Diğer"

def test_sirket_tablosu():
    # Küçük bir sahte liste: iki alan adı aynı şirkete (Google), biri bilinmiyor.
    liste = {
        "ads.google.com": {"sirket": "Google", "kategoriler": ["Advertising"]},
        "google-analytics.com": {"sirket": "Google", "kategoriler": ["Analytics"]},
    }
    istekler = [
        {"alan_adi": "ads.google.com"},
        {"alan_adi": "google-analytics.com"},
        {"alan_adi": "ads.google.com"},
        {"alan_adi": "bilinmeyen.com"},
        {"alan_adi": "ornek.com"},
    ]
    satirlar = sirket_tablosu(istekler, "ornek.com", liste)

    # Sitenin kendisi (ornek.com) tabloya girmez: Google + bilinmeyen.com = 2 satır.
    assert len(satirlar) == 2
    # Google en üstte, grup "Reklam", 2 farklı alan adı (tekrar eden sayılmaz).
    assert satirlar[0] == {"sirket": "Google", "grup": "Reklam", "alan_adi_sayisi": 2,
                           "istek_sayisi": 3,
                           "alan_adlari": ["ads.google.com", "google-analytics.com"]}
    assert satirlar[1]["sirket"] == "bilinmeyen.com"
    assert satirlar[1]["grup"] == "Bilinmiyor"



def test_durum_takipcileri():
    liste = {
        "reklam.com": {"sirket": "ReklamAS", "kategoriler": ["Advertising"]},
        "olcum.com": {"sirket": "OlcumAS", "kategoriler": ["Analytics"]},
        "cdn.com": {"sirket": "CdnAS", "kategoriler": ["CDN"]},
    }
    istekler = [
        {"alan_adi": "reklam.com"},
        {"alan_adi": "olcum.com"},
        {"alan_adi": "cdn.com"},
        {"alan_adi": "bilinmeyen.com"},
        {"alan_adi": "ornek.com"},
    ]
    # CDN, bilinmeyen ve sitenin kendisi sayılmaz.
    assert durum_takipcileri(istekler, "ornek.com", liste) == {"ReklamAS", "OlcumAS"}


def test_taraf_sayilari():
    from cerez_izi.analiz.takipci import taraf_sayilari
    istekler = [{"alan_adi": "ornek.com"}, {"alan_adi": "reklam.com"}, {"alan_adi": "reklam.com"}]
    assert taraf_sayilari(istekler, "ornek.com") == (1, 2)

def test_istek_gruplari():
    from cerez_izi.analiz.takipci import istek_gruplari
    liste = {
        "reklam.com": {"sirket": "ReklamAS", "kategoriler": ["Advertising"]},
        "olcum.com": {"sirket": "OlcumAS", "kategoriler": ["Analytics"]},
        "cdn.com": {"sirket": "CdnAS", "kategoriler": ["CDN"]},
    }
    istekler = [
        {"alan_adi": "ornek.com"},
        {"alan_adi": "ornek.com"},
        {"alan_adi": "reklam.com"},
        {"alan_adi": "olcum.com"},
        {"alan_adi": "cdn.com"},
        {"alan_adi": "bilinmeyen.com"},
    ]
    # Sitenin kendisi 2, reklam 1, istatistik 1; CDN ve bilinmeyen "Diğer"e gider.
    assert istek_gruplari(istekler, "ornek.com", liste) == {
        "Sitenin kendisi": 2, "Reklam şirketleri": 1, "İstatistik şirketleri": 1, "Diğer": 2,
    }
