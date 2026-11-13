import sys
from pathlib import Path

KOK = Path(__file__).parent.parent
# scripts ve cerez_izi/olcum klasörlerini import edebilmek için yola ekliyoruz
sys.path.append(str(KOK / "scripts"))
sys.path.append(str(KOK / "cerez_izi" / "olcum"))

from toplu_tarama import ozet_satiri_yap, pencere_turlerini_say


def bos_durum():
    return {"basarili": True, "istekler": []}


def test_ozet_satirinda_pencere_turu_var():
    veri = {
        "url": "https://ornek.com",
        "durumlar": {"izin_yok": bos_durum(), "reddet": bos_durum(), "kabul_et": bos_durum()},
        "pencere": {"pencere_turu": "yok"},
        "hata": None,
    }
    assert ozet_satiri_yap(veri, "haber")["pencere_turu"] == "yok"
    # Eski JSON'larda alan yoksa boş kalır
    veri["pencere"] = {}
    assert ozet_satiri_yap(veri, "haber")["pencere_turu"] == ""


def test_pencere_turlerini_say():
    satirlar = [{"pencere_turu": "yok"}, {"pencere_turu": "yok"}, {"pencere_turu": "secenekli"}, {"pencere_turu": ""}]
    assert pencere_turlerini_say(satirlar) == {"yok": 2, "secenekli": 1, "bos": 1}
