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