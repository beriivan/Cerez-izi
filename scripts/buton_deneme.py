import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

# cerez_izi/olcum klasörünü import edebilmek için yola ekliyoruz
sys.path.append(str(Path(__file__).parent.parent / "cerez_izi" / "olcum"))

from buton_bulucu import REDDET_KELIMELERI, buton_tikla

# Adres komut satırından verilir, verilmezse bu site denenir
url = sys.argv[1] if len(sys.argv) > 1 else "https://www.hurriyet.com.tr"

with sync_playwright() as p:
    # headless=False: tarayıcı penceresi görünür açılır, ne olduğunu izleyebilirsin
    tarayici = p.chromium.launch(headless=False)
    sayfa = tarayici.new_context().new_page()
    sayfa.goto(url, timeout=30000)

    # Çerez penceresinin ekrana gelmesi için bekle
    sayfa.wait_for_timeout(5000)

    tiklandi = buton_tikla(sayfa, REDDET_KELIMELERI)
    print("Site:", url)
    print("Reddet butonu:", "tıklandı" if tiklandi else "bulunamadı")

    # Sonucu görebilmen için pencereyi biraz açık tut
    sayfa.wait_for_timeout(5000)
    tarayici.close()
