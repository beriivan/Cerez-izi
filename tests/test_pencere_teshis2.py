import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent / "scripts"))

from pencere_teshis2 import JS_KUTULAR, kutuyu_yaz


def test_kutuyu_yaz():
    kutu = {"etiket": "div", "kimlik": "cerez-kutusu", "gorunur": True,
            "metin": "Çerezler kullanılır", "kisa_metinler": ["Tamam", "Ayarlar"]}
    yazi = kutuyu_yaz(kutu)
    assert "cerez-kutusu" in yazi and "Tamam / Ayarlar" in yazi


def test_js_kutular_yerel_sayfada():
    # Gerçek siteye gitmeden, küçük bir yerel sayfada JS'in çalıştığını doğrular
    from playwright.sync_api import sync_playwright
    html = "<body><div id='c'><p>Çerezler kullanılır <a href='#'>çerezlerle</a></p><button>Tamam</button></div></body>"
    with sync_playwright() as p:
        tarayici = p.chromium.launch(headless=True)
        sayfa = tarayici.new_page()
        sayfa.set_content(html)
        kutular = sayfa.evaluate(JS_KUTULAR)
        tarayici.close()
    assert kutular and "Tamam" in kutular[0]["kisa_metinler"]
    python -m pytest tests/test_pencere_teshis2.py
