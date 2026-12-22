import sys
from pathlib import Path

import geoip2.database
import pytest
from scipy.constants import calorie_IT

from cerez_izi.analiz.ulke import ulke_bul, ulkeleri_say, ULKE_DOSYASI,ip_ulkeleri_bul,ulke_adi_bul

sys.path.append(str(Path(__file__).resolve().parent.parent))


@pytest.mark.skipif(not ULKE_DOSYASI.exists(), reason="Ülke veritabanı dosyasında yok")
def test_ulke_bul():
    okuyucu = geoip2.database.Reader(ULKE_DOSYASI)
    assert ulke_bul("8.8.8.8", okuyucu) == "US"
    assert ulke_bul("10.0.0.1", okuyucu) is None
    assert ulke_bul("bozuk", okuyucu) is None


def test_ulkeleri_say():
    # Sahte IP -> ülke sözlüğü; 3.3.3.3'ün ülkesi bilinmiyor.
    ip_ulke = {"1.1.1.1": "US", "2.2.2.2": "DE", "3.3.3.3": None}
    istekler = [
        {"alan_adi": "a.com", "ip": "1.1.1.1"},
        {"alan_adi": "a.com", "ip": "1.1.1.1"},
        {"alan_adi": "b.com", "ip": "1.1.1.1"},
        {"alan_adi": "c.de", "ip": "2.2.2.2"},
        {"alan_adi": "d.com", "ip": "3.3.3.3"},
        {"alan_adi": "ornek.com", "ip": "9.9.9.9"}, ]
    sonuc = ulkeleri_say(istekler, "ornek.com", ip_ulke)
    assert sonuc == {"US": 2, "DE": 1, "Bilinmiyor": 1}

@pytest.mark.skipif(not ULKE_DOSYASI.exists(), reason="Ülke veritabanı dosyası yok")
def test_ip_ulkeleri_bul():
    okuyucu = geoip2.database.Reader(ULKE_DOSYASI)
    istekler = [
        {"ip": "8.8.8.8"},
        {"ip": "8.8.8.8"},
        {"ip": "10.0.0.1"},
        {"alan_adi": "ip-yok.com"},
    ]
    sonuc = ip_ulkeleri_bul(istekler, okuyucu)
    # Aynı IP bir kez yazılır, IP'si olmayan istek atlanır, bilinmeyen IP None olur.
    assert sonuc == {"8.8.8.8": "US", "10.0.0.1": None}

def test_ulke_adi_bul():
    assert ulke_adi_bul("US") == "ABD"
    assert ulke_adi_bul("TR") == "Türkiye"
    assert ulke_adi_bul("BR") == "BR"
    assert ulke_adi_bul("Bilinmiyor") == "Bilinmiyor"


def test_ulke_yuzdeleri():
    from cerez_izi.analiz.ulke import ulke_yuzdeleri
    assert ulke_yuzdeleri({"US": 5, "DE": 5}) == [("US", 50), ("DE", 50)]
    # Bütün ülkeler kendi adıyla, çoktan aza sıralı gelir
    assert ulke_yuzdeleri({"FR": 1, "US": 5, "NL": 1, "DE": 3}) == [
        ("US", 50), ("DE", 30), ("FR", 10), ("NL", 10)]
