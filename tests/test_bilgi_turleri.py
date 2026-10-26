import sys
from pathlib import Path

# Proje kökünü yola ekliyoruz ki cerez_izi paketini import edebilelim
sys.path.append(str(Path(__file__).resolve().parent.parent))

from cerez_izi.analiz.bilgi_turleri import anahtar_turu_bul,istek_bilgi_turleri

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