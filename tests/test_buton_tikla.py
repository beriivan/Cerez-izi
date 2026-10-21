import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

# cerez_izi/olcum klasörünü import edebilmek için yola ekliyoruz
sys.path.append(str(Path(__file__).parent.parent / "cerez_izi" / "olcum"))

from buton_bulucu import KABUL_KELIMELERI, REDDET_KELIMELERI, buton_tikla

# İnternet gerektirmeyen sahte çerez penceresi: tıklanan buton sayfa başlığını değiştirir
SAHTE_SAYFA = """
<title>baslangic</title>
<button onclick="document.title='reddet'">Tümünü Reddet</button>
<button onclick="document.title='kabul'">Tümünü Kabul Et</button>
"""


def sayfa_ac(p):
    tarayici = p.chromium.launch(headless=True)
    sayfa = tarayici.new_context().new_page()
    sayfa.set_content(SAHTE_SAYFA)
    return tarayici, sayfa


def test_reddet_tiklanir():
    with sync_playwright() as p:
        tarayici, sayfa = sayfa_ac(p)
        assert buton_tikla(sayfa, REDDET_KELIMELERI) is True
        assert sayfa.title() == "reddet"
        tarayici.close()


def test_kabul_tiklanir():
    with sync_playwright() as p:
        tarayici, sayfa = sayfa_ac(p)
        assert buton_tikla(sayfa, KABUL_KELIMELERI, REDDET_KELIMELERI) is True
        assert sayfa.title() == "kabul"
        tarayici.close()


def test_buton_yoksa_false():
    with sync_playwright() as p:
        tarayici = p.chromium.launch(headless=True)
        sayfa = tarayici.new_context().new_page()
        sayfa.set_content("<title>bos</title><button>Ayarlar</button>")
        assert buton_tikla(sayfa, REDDET_KELIMELERI) is False
        assert sayfa.title() == "bos"
        tarayici.close()
