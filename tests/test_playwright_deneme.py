import sys
from pathlib import Path

# scripts klasörünü import edebilmek için yola ekliyoruz
sys.path.append(str(Path(__file__).parent.parent / "scripts"))

from playwright_deneme import baslik_getir


def test_baslik_getir():
    url = "data:text/html,<title>Deneme Sayfasi</title>"
    assert baslik_getir(url) == "Deneme Sayfasi"
