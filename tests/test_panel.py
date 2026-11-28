import json
import sys
from pathlib import Path

# Proje kökünü yola ekliyoruz ki cerez_izi paketini import edebilelim
sys.path.append(str(Path(__file__).resolve().parent.parent))

from cerez_izi.analiz.panel import site_ozeti, tum_siteler_ozeti


def test_site_ozeti_olculen_site():
    # sahte liste:ads.google.com ->Google
    liste = {"ads.google.com": {"sirket": "Google", "kategoriler": ["Advertising"]}}


    tarama = {
        "url": "https://www.ornek.com",
        "durumlar": {
            "izin_yok": {"basarili": True,
                         "istekler": [{"alan_adi": "ads.google.com", "parametreler": {}, "govde_parametreleri": {}}, ]},
            "reddet": {"basarili": False, "istekler": []},
            "kabul_et": {"basarili": False, "istekler": []},
        },
    }
    ozet = site_ozeti(tarama, liste)
    # "İzin yok"ta 1 şirket (Google), diğer durumlar ölçülemedi (None), not E.
    assert ozet == {"site": "ornek.com", "izin_yok": 1, "reddet": None, "kabul_et": None, "not": "E"}


def test_site_ozeti_olculemeyen_site():
    # Hiçbir durum ölçülemediyse sayılar None, not "—" olur.
    tarama = {
        "url": "https://www.ornek.com",
        "durumlar": {
            "izin_yok": {"basarili": False, "istekler": []},
            "reddet": {"basarili": False, "istekler": []},
            "kabul_et": {"basarili": False, "istekler": []},
        },
    }
    ozet = site_ozeti(tarama, {})
    assert ozet["izin_yok"] is None
    assert ozet["not"] == "—"


def test_tum_siteler_ozeti(tmp_path):
    # Hiçbir durumu ölçülememiş basit bir tarama; iki farklı site için dosya yazıyoruz.
    durumlar = {
        "izin_yok": {"basarili": False, "istekler": []},
        "reddet": {"basarili": False, "istekler": []},
        "kabul_et": {"basarili": False, "istekler": []},
    }
    for ad in ("a.com", "b.com"):
        tarama = {"url": f"https://www.{ad}", "durumlar": durumlar}
        with open(tmp_path / f"{ad}.json", "w", encoding="utf-8") as f:
            json.dump(tarama, f)

    ozetler = tum_siteler_ozeti(tmp_path, {})
    # İki dosya var, alfabetik sırayla a.com ve b.com gelir.
    assert len(ozetler) == 2
    assert ozetler[0]["site"] == "a.com"
    assert ozetler[1]["site"] == "b.com"
