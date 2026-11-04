import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent / "scripts"))

from pencere_teshis import bilgiyi_yaz, cerez_ipucu_mu, metni_sadelestir


def test_metni_sadelestir_turkce():
    assert metni_sadelestir("ÇEREZLERİ REDDET") == "cerezleri reddet"


def test_cerez_ipucu_mu():
    assert cerez_ipucu_mu("Tüm Çerezleri Kabul Et")
    assert not cerez_ipucu_mu("Ana Sayfa")


def test_bilgiyi_yaz_bos_ve_dolu():
    bos = {"url": "https://a.com", "adaylar": [], "cmp": [], "iframe_sayisi": 0, "hata": None}
    assert "yok" in bilgiyi_yaz(bos)
    dolu = dict(bos, adaylar=["button: Kabul Et"], cmp=["onetrust"])
    yazi = bilgiyi_yaz(dolu)
    assert "button: Kabul Et" in yazi and "onetrust" in yazi
