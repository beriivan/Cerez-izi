import sys
from pathlib import Path

# cerez_izi/olcum klasörünü import edebilmek için yola ekliyoruz
sys.path.append(str(Path(__file__).parent.parent / "cerez_izi" / "olcum"))

from uc_durum import DURUMLAR, siteyi_uc_durumda_tara
import json

# Adres komut satırından verilir, verilmezse bu site denenir
url = sys.argv[1] if len(sys.argv) > 1 else "https://www.hurriyet.com.tr"

print("Site:", url)
print("Üç durum ölçülüyor, yaklaşık 1 dakika sürer, bekle...")

dosya = siteyi_uc_durumda_tara(url)

with open(dosya, encoding="utf-8") as f:
    veri = json.load(f)

print("JSON yazıldı:", dosya)
print()
for durum in DURUMLAR:
    d = veri["durumlar"][durum]
    print(
        durum,
        "| başarılı:", d["basarili"],
        "| buton:", d.get("buton_yontemi", "-"),
        "| çerez:", len(d["cerezler"]),
        "| istek:", len(d["istekler"]),
        "| tcf:", d["tcf"] is not None,
        "| izin:", d["izin_istekleri"],
    )
print("Hata:", veri["hata"])
