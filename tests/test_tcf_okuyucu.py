import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

# cerez_izi/olcum klasörünü import edebilmek için yola ekliyoruz
sys.path.append(str(Path(__file__).parent.parent / "cerez_izi" / "olcum"))

import uc_durum
from tcf_okuyucu import tcf_oku, tcf_sonucunu_cevir

# Sahte TCF'li sayfa: __tcfapi izin kaydını verir (amaç 1, 2 ve 3'e izin, 4'e izin yok)
TCF_VAR = """
<title>x</title>
<script>
window.__tcfapi = function (komut, surum, cevap) {
  cevap({
    purpose: { consents: {1: true, 2: true, 3: true, 4: false} },
    specialFeatureOptins: {1: true, 2: false},
    vendor: { consents: {10: true, 20: true, 30: false} }
  }, true);
};
</script>
"""

# __tcfapi var ama izin kaydı vermiyor (başarısız cevap)
TCF_BASARISIZ = """
<title>x</title>
<script>
window.__tcfapi = function (komut, surum, cevap) { cevap(null, false); };
</script>
"""

TCF_YOK = "<title>x</title><p>merhaba</p>"


def sayfa_ac(p, html):
    tarayici = p.chromium.launch(headless=True)
    sayfa = tarayici.new_context().new_page()
    sayfa.set_content(html)
    return tarayici, sayfa


def test_tcf_sonucunu_cevir_bos():
    assert tcf_sonucunu_cevir(None) is None


def test_tcf_sonucunu_cevir_dolu():
    ham = {"amaclar": [1, 2], "ozel_ozellikler": [1], "sirket_sayisi": 5}
    assert tcf_sonucunu_cevir(ham) == {
        "var": True,
        "amaclar": [1, 2],
        "ozel_ozellikler": [1],
        "sirket_sayisi": 5,
    }


def test_tcf_okunur():
    with sync_playwright() as p:
        tarayici, sayfa = sayfa_ac(p, TCF_VAR)
        sonuc = tcf_oku(sayfa)
        tarayici.close()
    # Sadece 'true' olanlar sayılır: amaç 4, özel özellik 2, şirket 30 dışarıda kalmalı
    assert sonuc == {
        "var": True,
        "amaclar": [1, 2, 3],
        "ozel_ozellikler": [1],
        "sirket_sayisi": 2,
    }


def test_tcf_yoksa_none():
    with sync_playwright() as p:
        tarayici, sayfa = sayfa_ac(p, TCF_YOK)
        assert tcf_oku(sayfa) is None
        tarayici.close()


def test_tcf_basarisizsa_none():
    with sync_playwright() as p:
        tarayici, sayfa = sayfa_ac(p, TCF_BASARISIZ)
        assert tcf_oku(sayfa) is None
        tarayici.close()


def test_uc_durum_tcf_alani_var():
    # TCF kullanmayan sayfada sonuçtaki tcf alanı None kalmalı
    sonuc, hata = uc_durum.durumu_olc(
        "data:text/html,<title>x</title>", "izin_yok", bekleme_sn=0, tikla_oncesi_bekleme_sn=0
    )
    assert hata is None
    assert "tcf" in sonuc
    assert sonuc["tcf"] is None
