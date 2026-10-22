# Çerez İzi - Veritabanı
# Görevi: tarama sonuçlarını SQLite veritabanına yazmak ve okumak.

import sqlite3
from pathlib import Path



KOK_KLASOR=Path(__file__).resolve().parent.parent.parent
VERITABANI_YOLU=KOK_KLASOR/"data"/"sonuclar"/"cerez_izi.db"

def veritabani_olustur(yol=VERITABANI_YOLU):
    baglanti = sqlite3.connect(yol)

    baglanti.execute("""
     CREATE TABLE IF NOT EXISTS taramalar(
     id INTEGER PRIMARY KEY ,
     url TEXT,
     kategori TEXT,
     tarih TEXT,
     not_harfi TEXT,
     basarili INTEGER)

       """  )
    baglanti.commit()
    baglanti.close()

def tarama_kaydet(url, kategori, tarih, not_harfi, basarili, yol=VERITABANI_YOLU):
    baglanti = sqlite3.connect(yol)
    baglanti.execute(
        "INSERT INTO taramalar (url, kategori, tarih, not_harfi, basarili) VALUES (?, ?, ?, ?, ?)",
        (url, kategori, tarih, not_harfi, basarili),
    )
    baglanti.commit()
    baglanti.close()


def taramalari_oku(yol=VERITABANI_YOLU):
    baglanti = sqlite3.connect(yol)
    satirlar = baglanti.execute("SELECT * FROM taramalar").fetchall()
    baglanti.close()
    return satirlar


