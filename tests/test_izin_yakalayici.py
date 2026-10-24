import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

# cerez_izi/olcum klasörünü import edebilmek için yola ekliyoruz
sys.path.append(str(Path(__file__).parent.parent / "cerez_izi" / "olcum"))

import uc_durum
from izin_yakalayici import izin_yakalayici_ekle, izinleri_oku


def sayfa_ac(p, html):
    tarayici = p.chromium.launch(headless=True)
    baglam = tarayici.new_context()
    izin_yakalayici_ekle(baglam)
    sayfa = baglam.new_page()
    sayfa.set_content(html)
    return tarayici, sayfa


def test_izin_istenmezse_bos_liste():
    with sync_playwright() as p:
        tarayici, sayfa = sayfa_ac(p, "<title>x</title><p>merhaba</p>")
        assert izinleri_oku(sayfa) == []
        tarayici.close()


def test_konum_izni_yakalanir():
    html = "<script>navigator.geolocation.getCurrentPosition(function(){}, function(){})</script>"
    with sync_playwright() as p:
        tarayici, sayfa = sayfa_ac(p, html)
        assert izinleri_oku(sayfa) == ["geolocation"]
        tarayici.close()


def test_bildirim_izni_yakalanir():
    html = "<script>Notification.requestPermission()</script>"
    with sync_playwright() as p:
        tarayici, sayfa = sayfa_ac(p, html)
        assert izinleri_oku(sayfa) == ["notifications"]
        tarayici.close()


def test_kamera_ve_mikrofon_yakalanir():
    # mediaDevices sadece güvenli bağlamda (https ya da localhost) vardır.
    # Bu yüzden testi küçük bir yerel sunucuyla çalıştırıyoruz.
    import threading
    from http.server import BaseHTTPRequestHandler, HTTPServer

    html = (
        "<title>x</title><script>"
        "navigator.mediaDevices.getUserMedia({video: true, audio: true}).catch(function(){})"
        "</script>"
    )

    class Isleyici(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(html.encode("utf-8"))

        def log_message(self, *args):
            # Test çıktısı kirlenmesin diye sunucu günlüğünü kapatıyoruz
            pass

    sunucu = HTTPServer(("127.0.0.1", 0), Isleyici)
    adres = "http://127.0.0.1:%d/" % sunucu.server_port
    is_parcacigi = threading.Thread(target=sunucu.serve_forever, daemon=True)
    is_parcacigi.start()
    try:
        with sync_playwright() as p:
            tarayici = p.chromium.launch(headless=True)
            baglam = tarayici.new_context()
            izin_yakalayici_ekle(baglam)
            sayfa = baglam.new_page()
            sayfa.goto(adres)
            sayfa.wait_for_timeout(500)
            assert izinleri_oku(sayfa) == ["camera", "microphone"]
            tarayici.close()
    finally:
        sunucu.shutdown()


def test_ayni_izin_iki_kez_istenirse_bir_kez_yazilir():
    html = "<script>Notification.requestPermission(); Notification.requestPermission()</script>"
    with sync_playwright() as p:
        tarayici, sayfa = sayfa_ac(p, html)
        assert izinleri_oku(sayfa) == ["notifications"]
        tarayici.close()


def test_uc_durum_izin_istekleri_alani_var():
    # Üç durumlu ölçümden gelen sonuçta izin_istekleri bir liste olmalı
    sonuc, hata = uc_durum.durumu_olc(
        "data:text/html,<title>x</title>", "izin_yok", bekleme_sn=0, tikla_oncesi_bekleme_sn=0
    )
    assert hata is None
    assert sonuc["izin_istekleri"] == []
