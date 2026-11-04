import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

# cerez_izi/olcum klasörünü import edebilmek için yola ekliyoruz
sys.path.append(str(Path(__file__).parent.parent / "cerez_izi" / "olcum"))

from buton_bulucu import REDDET_KELIMELERI, buton_tikla_bekleyerek

# Buton sayfa açıldıktan 1,5 saniye sonra eklenir (geç gelen çerez penceresi gibi)
GEC_GELEN = """
<title>baslangic</title>
<script>
setTimeout(function () {
  var b = document.createElement('button');
  b.textContent = 'Tümünü Reddet';
  b.onclick = function () { document.title = 'reddet'; };
  document.body.appendChild(b);
}, 1500);
</script>
"""


def sayfa_ac(p, html):
    tarayici = p.chromium.launch(headless=True)
    sayfa = tarayici.new_context().new_page()
    sayfa.set_content(html)
    return tarayici, sayfa


def test_gec_gelen_buton_bulunur():
    with sync_playwright() as p:
        tarayici, sayfa = sayfa_ac(p, GEC_GELEN)
        assert buton_tikla_bekleyerek(sayfa, REDDET_KELIMELERI, en_fazla_sn=10) is True
        assert sayfa.title() == "reddet"
        tarayici.close()


def test_buton_hic_gelmezse_sure_dolunca_false():
    with sync_playwright() as p:
        tarayici, sayfa = sayfa_ac(p, "<title>bos</title><p>merhaba</p>")
        baslangic = time.time()
        assert buton_tikla_bekleyerek(sayfa, REDDET_KELIMELERI, en_fazla_sn=2) is False
        gecen = time.time() - baslangic
        # En az verilen süre kadar denemiş olmalı, ama çok da uzamamalı
        assert 2 <= gecen < 8
        tarayici.close()


def test_buton_hazirsa_beklemeden_tiklar():
    html = "<title>x</title><button onclick=\"document.title='reddet'\">Reject all</button>"
    with sync_playwright() as p:
        tarayici, sayfa = sayfa_ac(p, html)
        baslangic = time.time()
        assert buton_tikla_bekleyerek(sayfa, REDDET_KELIMELERI, en_fazla_sn=10) is True
        assert time.time() - baslangic < 5
        tarayici.close()
