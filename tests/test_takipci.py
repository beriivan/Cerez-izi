import json
import sys
from pathlib import Path

# Proje kökünü yola ekliyoruz ki cerez_izi paketini import edebilelim
sys.path.append(str(Path(__file__).resolve().parent.parent))

from cerez_izi.analiz.takipci import takipci_bul, tracker_radar_oku

import json
import sys
from pathlib import Path

# Proje kökünü yola ekliyoruz ki cerez_izi paketini import edebilelim
sys.path.append(str(Path(__file__).resolve().parent.parent))

from cerez_izi.analiz.takipci import takipci_bul, tracker_radar_oku


def test_tracker_radar_oku(tmp_path):
    # tmp_path: pytest'in verdiği geçici klasör, test bitince silinir
    ornek = {
        "domain": "reklam.com",
        "owner": {"name": "Reklam Ltd", "displayName": "Reklam"},
        "categories": ["Advertising"],
    }
    (tmp_path / "reklam.com.json").write_text(json.dumps(ornek), encoding="utf-8")

    liste = tracker_radar_oku(tmp_path)

    assert liste["reklam.com"] == {"sirket": "Reklam", "kategoriler": ["Advertising"]}


def test_takipci_bul():
    liste = {"reklam.com": {"sirket": "Reklam", "kategoriler": ["Advertising"]}}
    # Bulunan alan adı
    assert takipci_bul("reklam.com", liste)["sirket"] == "Reklam"
    # Büyük harf ve baştaki nokta sorun olmamalı
    assert takipci_bul(".Reklam.com", liste)["sirket"] == "Reklam"
    # Listede olmayan alan adı
    assert takipci_bul(
        "yok-boyle-site.com", liste) == {"sirket": "Bilinmiyor", "kategoriler": []}