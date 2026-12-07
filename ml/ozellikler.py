# Yapay zekâ için özellik çıkarma: her üçüncü taraf alan adı için tek satır özellik.
# Giriş: tarayıcının ürettiği JSON sözlüklerinin listesi (CLAUDE.md bölüm 5).
import csv
import json
import re
import sys
from pathlib import Path

# cerez_izi/olcum klasörünü import edebilmek için yola ekliyoruz
sys.path.append(str(Path(__file__).resolve().parent.parent / "olcum"))

from tarayici import alan_adi_bul

# Yanıt boyutu JSON'da tutulmadığı için 1x1 pikseli doğrudan ölçemiyoruz.
# Yaklaşık özellik: görsel/ping türünde ve parametreli istek.
PIKSEL_TURLERI = ("image", "ping")

# Uzun kimlik benzeri değer: en az 16 karakter, yalnızca harf/rakam/-_ ve en az bir rakam
KIMLIK_DESENI = re.compile(r"^(?=.*\d)[A-Za-z0-9_\-]{16,}$")


def kimlik_benzeri_mi(deger):
    """Değer 'a81f3c9d0b7e4412' gibi uzun bir kimliğe benziyorsa True döner."""
    return bool(KIMLIK_DESENI.match(str(deger)))


def istek_kimlik_iceriyor_mu(istek):
    """İsteğin URL parametrelerinde veya POST gövdesinde kimlik benzeri değer var mı?"""
    degerler = list(istek.get("parametreler", {}).values())
    degerler += list(istek.get("govde_parametreleri", {}).values())
    return any(kimlik_benzeri_mi(d) for d in degerler)


def bos_ozellik():
    """Yeni bir alan adı için başlangıç değerleri."""
    return {"site_sayisi": 0, "istek_sayisi": 0, "piksel_benzeri": 0, "kimlik_parametresi": 0, "ucuncu_taraf_cerez": 0}


def alan_adi_ozellikleri(veriler):
    """JSON sonuçlarından her üçüncü taraf alan adı için özellik sözlüğü çıkarır.

    Dönen: {alan_adi: {"site_sayisi", "istek_sayisi", "piksel_benzeri",
                       "kimlik_parametresi", "ucuncu_taraf_cerez"}}
    Üç durumun (izin yok / reddet / kabul et) verisi birlikte sayılır.
    """
    ozellikler = {}
    # Her alan adının hangi sitelerde görüldüğü
    gorulen_siteler = {}

    for veri in veriler:
        site = alan_adi_bul(veri["url"])
        for durum in veri["durumlar"].values():
            for istek in durum.get("istekler", []):
                alan = istek["alan_adi"]
                # Sitenin kendi istekleri üçüncü taraf değil
                if alan == site:
                    continue
                o = ozellikler.setdefault(alan, bos_ozellik())
                o["istek_sayisi"] += 1
                gorulen_siteler.setdefault(alan, set()).add(site)
                if istek["tur"] in PIKSEL_TURLERI and istek.get("parametreler"):
                    o["piksel_benzeri"] = 1
                if istek_kimlik_iceriyor_mu(istek):
                    o["kimlik_parametresi"] = 1
            for cerez in durum.get("cerezler", []):
                if not cerez["ucuncu_taraf"]:
                    continue
                alan = alan_adi_bul(cerez["alan_adi"])
                # Çerez yazan ama hiç istek atmamış bir alan adı da özellik tablosuna girer
                o = ozellikler.setdefault(alan, bos_ozellik())
                o["ucuncu_taraf_cerez"] = 1
                gorulen_siteler.setdefault(alan, set()).add(site)

    for alan, siteler in gorulen_siteler.items():
        ozellikler[alan]["site_sayisi"] = len(siteler)
    return ozellikler


def jsonlari_oku(klasor):
    """Klasördeki tarama JSON'larını okur, sözlük listesi döndürür (ozet.csv gibi dosyaları atlar)."""
    veriler = []
    for dosya in sorted(Path(klasor).glob("*.json")):
        with open(dosya, encoding="utf-8") as f:
            veri = json.load(f)
        # Tarama sonucu olmayan JSON'ları atla
        if "durumlar" in veri and "url" in veri:
            veriler.append(veri)
    return veriler


def ozellikleri_csv_yaz(ozellikler, dosya):
    """Özellik sözlüğünü CSV'ye yazar: en çok sitede görülen alan adı en üstte."""
    sutunlar = ["alan_adi"] + list(bos_ozellik().keys())
    siralanmis = sorted(ozellikler.items(), key=lambda cift: (-cift[1]["site_sayisi"], cift[0]))
    Path(dosya).parent.mkdir(parents=True, exist_ok=True)
    # utf-8-sig: Excel'de Türkçe karakterler bozulmasın
    with open(dosya, "w", encoding="utf-8-sig", newline="") as f:
        yazici = csv.DictWriter(f, fieldnames=sutunlar)
        yazici.writeheader()
        for alan, o in siralanmis:
            yazici.writerow(dict(o, alan_adi=alan))


if __name__ == "__main__":
    # Kullanım: python cerez_izi/ml/ozellikler.py   (data/sonuclar/deneme30 -> data/ozellikler.csv)
    kok = Path(__file__).resolve().parent.parent.parent
    veriler = jsonlari_oku(kok / "data" / "sonuclar" / "deneme30")
    sonuc = alan_adi_ozellikleri(veriler)
    ozellikleri_csv_yaz(sonuc, kok / "data" / "ozellikler.csv")
    print("Okunan site:", len(veriler))
    print("Üçüncü taraf alan adı:", len(sonuc))
    print("Tablo:", kok / "data" / "ozellikler.csv")# Yapay zekâ için özellik çıkarma: her üçüncü taraf alan adı için tek satır özellik.
# Giriş: tarayıcının ürettiği JSON sözlüklerinin listesi (CLAUDE.md bölüm 5).
import csv
import json
import re
import sys
from pathlib import Path

# cerez_izi/olcum klasörünü import edebilmek için yola ekliyoruz
sys.path.append(str(Path(__file__).resolve().parent.parent / "olcum"))

from tarayici import alan_adi_bul

# Yanıt boyutu JSON'da tutulmadığı için 1x1 pikseli doğrudan ölçemiyoruz.
# Yaklaşık özellik: görsel/ping türünde ve parametreli istek.
PIKSEL_TURLERI = ("image", "ping")

# Uzun kimlik benzeri değer: en az 16 karakter, yalnızca harf/rakam/-_ ve en az bir rakam
KIMLIK_DESENI = re.compile(r"^(?=.*\d)[A-Za-z0-9_\-]{16,}$")


def kimlik_benzeri_mi(deger):
    """Değer 'a81f3c9d0b7e4412' gibi uzun bir kimliğe benziyorsa True döner."""
    return bool(KIMLIK_DESENI.match(str(deger)))


def istek_kimlik_iceriyor_mu(istek):
    """İsteğin URL parametrelerinde veya POST gövdesinde kimlik benzeri değer var mı?"""
    degerler = list(istek.get("parametreler", {}).values())
    degerler += list(istek.get("govde_parametreleri", {}).values())
    return any(kimlik_benzeri_mi(d) for d in degerler)


def bos_ozellik():
    """Yeni bir alan adı için başlangıç değerleri."""
    return {"site_sayisi": 0, "istek_sayisi": 0, "piksel_benzeri": 0, "kimlik_parametresi": 0, "ucuncu_taraf_cerez": 0}


def alan_adi_ozellikleri(veriler):
    """JSON sonuçlarından her üçüncü taraf alan adı için özellik sözlüğü çıkarır.

    Dönen: {alan_adi: {"site_sayisi", "istek_sayisi", "piksel_benzeri",
                       "kimlik_parametresi", "ucuncu_taraf_cerez"}}
    Üç durumun (izin yok / reddet / kabul et) verisi birlikte sayılır.
    """
    ozellikler = {}
    # Her alan adının hangi sitelerde görüldüğü
    gorulen_siteler = {}

    for veri in veriler:
        site = alan_adi_bul(veri["url"])
        for durum in veri["durumlar"].values():
            for istek in durum.get("istekler", []):
                alan = istek["alan_adi"]
                # Sitenin kendi istekleri üçüncü taraf değil
                if alan == site:
                    continue
                o = ozellikler.setdefault(alan, bos_ozellik())
                o["istek_sayisi"] += 1
                gorulen_siteler.setdefault(alan, set()).add(site)
                if istek["tur"] in PIKSEL_TURLERI and istek.get("parametreler"):
                    o["piksel_benzeri"] = 1
                if istek_kimlik_iceriyor_mu(istek):
                    o["kimlik_parametresi"] = 1
            for cerez in durum.get("cerezler", []):
                if not cerez["ucuncu_taraf"]:
                    continue
                alan = alan_adi_bul(cerez["alan_adi"])
                # Çerez yazan ama hiç istek atmamış bir alan adı da özellik tablosuna girer
                o = ozellikler.setdefault(alan, bos_ozellik())
                o["ucuncu_taraf_cerez"] = 1
                gorulen_siteler.setdefault(alan, set()).add(site)

    for alan, siteler in gorulen_siteler.items():
        ozellikler[alan]["site_sayisi"] = len(siteler)
    return ozellikler


def jsonlari_oku(klasor):
    """Klasördeki tarama JSON'larını okur, sözlük listesi döndürür (ozet.csv gibi dosyaları atlar)."""
    veriler = []
    for dosya in sorted(Path(klasor).glob("*.json")):
        with open(dosya, encoding="utf-8") as f:
            veri = json.load(f)
        # Tarama sonucu olmayan JSON'ları atla
        if "durumlar" in veri and "url" in veri:
            veriler.append(veri)
    return veriler


def ozellikleri_csv_yaz(ozellikler, dosya):
    """Özellik sözlüğünü CSV'ye yazar: en çok sitede görülen alan adı en üstte."""
    sutunlar = ["alan_adi"] + list(bos_ozellik().keys())
    siralanmis = sorted(ozellikler.items(), key=lambda cift: (-cift[1]["site_sayisi"], cift[0]))
    Path(dosya).parent.mkdir(parents=True, exist_ok=True)
    # utf-8-sig: Excel'de Türkçe karakterler bozulmasın
    with open(dosya, "w", encoding="utf-8-sig", newline="") as f:
        yazici = csv.DictWriter(f, fieldnames=sutunlar)
        yazici.writeheader()
        for alan, o in siralanmis:
            yazici.writerow(dict(o, alan_adi=alan))


if __name__ == "__main__":
    # Kullanım: python cerez_izi/ml/ozellikler.py   (data/sonuclar/deneme30 -> data/ozellikler.csv)
    kok = Path(__file__).resolve().parent.parent.parent
    veriler = jsonlari_oku(kok / "data" / "sonuclar" / "deneme30")
    sonuc = alan_adi_ozellikleri(veriler)
    ozellikleri_csv_yaz(sonuc, kok / "data" / "ozellikler.csv")
    print("Okunan site:", len(veriler))
    print("Üçüncü taraf alan adı:", len(sonuc))
    print("Tablo:", kok / "data" / "ozellikler.csv")
