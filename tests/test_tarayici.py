import sys
from pathlib import Path

# cerez_izi/olcum klasörünü import edebilmek için yola ekliyoruz
sys.path.append(str(Path(__file__).parent.parent / "cerez_izi" / "olcum"))

from tarayici import siteyi_ac


def test_siteyi_ac_basarili():
    # İnternet gerektirmeyen küçük bir sayfa; beklemeyi 0 yapıyoruz ki test hızlı olsun
    url = "data:text/html,<title>Deneme Sayfasi</title>"
    sonuc = siteyi_ac(url, bekleme_sn=0)
    assert sonuc["basarili"] is True
    assert sonuc["baslik"] == "Deneme Sayfasi"


def test_siteyi_ac_hatali_adres():
    # Var olmayan adres: program çökmemeli, hatayı sonuca yazmalı
    sonuc = siteyi_ac("http://bu-adres-yok-olmali.invalid", bekleme_sn=0)
    assert sonuc["basarili"] is False
    assert sonuc["hata"] is not None
