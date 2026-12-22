import sys
from pathlib import Path

# Proje kökünü yola ekliyoruz ki cerez_izi paketini import edebilelim
sys.path.append(str(Path(__file__).resolve().parent.parent))

from cerez_izi.analiz.bilgi_turleri import anahtar_turu_bul,istek_bilgi_turleri,durum_bilgi_sirketleri,izin_adlari_bul

def test_anahtar_turu_bul():
    # Her bilgi türünden bir örnek parametre: doğru türü bulmalı.
    assert anahtar_turu_bul("dl") == "sayfa"
    assert anahtar_turu_bul("dr") == "referrer"
    assert anahtar_turu_bul("uid") == "kimlik"
    assert anahtar_turu_bul("sr") == "cihaz"
    assert anahtar_turu_bul("lat") == "konum"
    assert anahtar_turu_bul("email") == "kisisel"
    # Büyük harf sorun olmamalı.
    assert anahtar_turu_bul("UID") == "kimlik"
    # Listede olmayan parametre None döndürmeli.
    assert anahtar_turu_bul("xyz") is None

def test_istek_bilgi_turleri():
    istek={"parametreler":{"uid":"a81f","dl": "https://ornek.com/haber","sr":"1920x1080"},
           "govde_parametreleri":{}
           }
    assert  istek_bilgi_turleri(istek) == {"kimlik","sayfa","cihaz"}
    istek_post={"parametreler":{},"govde_parametreleri":{"email":"x"}}
    assert istek_bilgi_turleri(istek_post) == {"kisisel"}
    assert istek_bilgi_turleri({"parametreler":{},"govde_parametreleri":{}})==set()

def test_durum_bilgi_sirketleri():
        liste = {"reklam.com": {"sirket": "Reklam", "kategoriler": []}}
        istekler = [
            # Takipçi şirkete kimlik ve sayfa gidiyor.
            {"alan_adi": "reklam.com", "parametreler": {"uid": "1", "dl": "x"}, "govde_parametreleri": {}},
            # Sitenin kendisi: sayılmamalı.
            {"alan_adi": "ornek.com.tr", "parametreler": {"uid": "1"}, "govde_parametreleri": {}},
            # Şirketi bilinmeyen alan adına cihaz bilgisi gidiyor.
            {"alan_adi": "baska.com", "parametreler": {"sr": "1"}, "govde_parametreleri": {}},
        ]
        sonuc = durum_bilgi_sirketleri(istekler, "ornek.com.tr", liste)
        assert sonuc == {"kimlik": {"Reklam"}, "sayfa": {"Reklam"}, "cihaz": {"baska.com"}}

def test_izin_adlari_bul():
    # Bilinen izinler sade Türkçeye çevrilir.
    assert izin_adlari_bul(["notifications", "geolocation"]) == ["Bildirim gönderme", "Konumunuz"]
    # Bilinmeyen izin kendi adıyla kalır, boş liste boş döner.
    assert izin_adlari_bul(["yeni-izin"]) == ["yeni-izin"]
    assert izin_adlari_bul([]) == []


def test_sirket_bilgi_sayilari():
    from cerez_izi.analiz.bilgi_turleri import sirket_bilgi_sayilari
    liste = {"reklam.com": {"sirket": "Reklam A.Ş.", "kategoriler": ["Advertising"]}}
    istekler = [
        {"alan_adi": "reklam.com", "parametreler": {"uid": "1", "dl": "x"}, "govde_parametreleri": {}},
        {"alan_adi": "reklam.com", "parametreler": {"uid": "1"}, "govde_parametreleri": {}},
        {"alan_adi": "yok.com", "parametreler": {}, "govde_parametreleri": {}},
        {"alan_adi": "site.com", "parametreler": {"uid": "1"}, "govde_parametreleri": {}},  # sitenin kendisi
    ]
    sonuc = sirket_bilgi_sayilari(istekler, "site.com", liste)
    assert sonuc == {"Reklam A.Ş.": {"kimlik": 2, "sayfa": 1}, "yok.com": {}}
