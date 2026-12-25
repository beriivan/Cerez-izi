import sys
from pathlib import Path
import sqlite3
import json
# Proje kökünü yola ekliyoruz ki cerez_izi paketini import edebilelim
sys.path.append(str(Path(__file__).resolve().parent.parent))

from cerez_izi.veri.veritabani import tarama_kaydet, taramalari_oku, veritabani_olustur,takipci_kaydet,sonucu_kaydet


def test_veritabani_olustur_ve_oku(tmp_path):
    # tmp_path: pytest'in verdiği geçici klasör, gerçek veritabanına dokunmuyoruz
    yol = tmp_path / "deneme.db"
    veritabani_olustur(yol)
    # Yeni oluşturulan veritabanı boş olmalı
    assert taramalari_oku(yol) == []


def test_tarama_kaydet(tmp_path):
    yol = tmp_path / "deneme.db"
    veritabani_olustur(yol)

    tarama_id = tarama_kaydet("https://ornek.com.tr", "haber", "2026-10-22", "C", 1, yol)


    satirlar = taramalari_oku(yol)

    assert len(satirlar) == 1
    # Satır: (id, url, kategori, tarih, not_harfi, basarili)
    assert satirlar[0][1:] == ("https://ornek.com.tr", "haber", "2026-10-22", "C", 1)
    assert tarama_id == 1

def test_takipciler_tablosu_var(tmp_path):
    yol = tmp_path / "deneme.db"
    veritabani_olustur(yol)

    baglanti = sqlite3.connect(yol)
    tablolar = baglanti.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
    baglanti.close()

    assert ("takipciler",) in tablolar

def test_takipci_kaydet(tmp_path):
        yol = tmp_path / "deneme.db"
        veritabani_olustur(yol)
        takipci_kaydet(1, "izin_yok", "google.com", "Google", "Analytics", None, yol)

        baglanti = sqlite3.connect(yol)
        satirlar = baglanti.execute("SELECT * FROM takipciler").fetchall()
        baglanti.close()

        assert satirlar == [(1, "izin_yok", "google.com", "Google", "Analytics", None)]

def test_sonucu_kaydet(tmp_path):
    # Küçük bir sahte tarama JSON'u hazırlıyoruz.
    # İki istek var: biri takipçiye (reklam.com), biri sitenin kendisine (ornek.com.tr).
    tarama = {
        "url": "https://www.ornek.com.tr",
        "tarih": "2026-10-24T14:00:00",
        "durumlar": {
            "izin_yok": {
                "basarili": True,
                "istekler": [
                    {"alan_adi": "reklam.com"},
                    {"alan_adi": "ornek.com.tr"},
                ],
            },
            "reddet": {"basarili": True, "istekler": []},
        },
    }
    json_yolu = tmp_path / "tarama.json"
    json_yolu.write_text(json.dumps(tarama), encoding="utf-8")

    # Küçük sahte bir şirket listesi, gerçek 3.357 dosyalık listeyi okumayalım.
    liste = {"reklam.com": {"sirket": "Reklam", "kategoriler": ["Advertising"]}}

    yol = tmp_path / "deneme.db"
    veritabani_olustur(yol)
    tarama_id = sonucu_kaydet(json_yolu, "haber", yol, liste)

    # Site "taramalar" tablosuna 1 satır olarak girmiş olmalı.
    assert tarama_id == 1

    # Takipçi tablosunda sadece reklam.com olmalı, sitenin kendi alan adı olmamalı.
    baglanti = sqlite3.connect(yol)
    satirlar = baglanti.execute("SELECT * FROM takipciler").fetchall()
    baglanti.close()
    assert satirlar == [(1, "izin_yok", "reklam.com", "Reklam", "Advertising", None)]


def test_bulgulari_bul():
    from cerez_izi.veri.veritabani import bulgulari_bul
    assert bulgulari_bul(0, None, set()) == []
    assert [b[0] for b in bulgulari_bul(3, 2, {"kimlik"})] == ["izinsiz_takip", "ret_sonrasi_takip", "ret_sonrasi_bilgi"]


def test_tum_sonuclari_kaydet(tmp_path):
    from cerez_izi.veri.veritabani import tum_sonuclari_kaydet
    istek = {"alan_adi": "reklam.com", "parametreler": {"uid": "gizli123"}, "govde_parametreleri": {}}
    dolu = {"basarili": True, "istekler": [istek] * 12, "izin_istekleri": ["geolocation"],
            "tcf": {"var": True, "amaclar": [1], "ozel_ozellikler": [], "sirket_sayisi": 5}}
    bos = {"basarili": False, "istekler": [], "izin_istekleri": [], "tcf": None}
    for ad in ("ornek.com.tr", "deneme.com"):
        tarama = {"url": f"https://{ad}", "tarih": "2026-12-22", "durumlar": {"izin_yok": dolu, "reddet": bos, "kabul_et": bos}}
        (tmp_path / f"{ad}.json").write_text(json.dumps(tarama), encoding="utf-8")
    (tmp_path / "siteler.csv").write_text("url,kategori\nhttps://www.ornek.com.tr,haber\n", encoding="utf-8")
    liste = {"reklam.com": {"sirket": "Reklam", "kategoriler": ["Advertising"]}}
    yol = tmp_path / "deneme.db"

    # İki kere çalıştırınca satırlar iki katına çıkmamalı; listede olmayan site yazılmamalı
    tum_sonuclari_kaydet(tmp_path, tmp_path / "siteler.csv", yol, liste)
    assert tum_sonuclari_kaydet(tmp_path, tmp_path / "siteler.csv", yol, liste) == 1
    baglanti = sqlite3.connect(yol)
    assert baglanti.execute("SELECT kategori, not_harfi, basarili FROM taramalar").fetchall() == [("haber", "E", 1)]
    # Parametrenin adı yazılır, değeri ("gizli123") yazılmaz
    assert baglanti.execute("SELECT sirket, bilgi_turu, anahtar FROM paylasilan_bilgiler").fetchall() == [("Reklam", "kimlik", "uid")]
    assert baglanti.execute("SELECT tur, numara FROM tcf_izinleri").fetchall() == [("amac", 1)]
    assert baglanti.execute("SELECT izin FROM tarayici_izinleri").fetchall() == [("Konumunuz",)]
    assert baglanti.execute("SELECT tur FROM bulgular").fetchall() == [("izinsiz_takip",)]
    baglanti.close()
