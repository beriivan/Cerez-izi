# Çerez İzi - Veritabanı
# Görevi: tarama sonuçlarını SQLite veritabanına yazmak ve okumak.
import json
import sqlite3
from pathlib import Path

from cerez_izi.analiz.takipci import takipci_bul, tracker_radar_oku, sitenin_kendisi
from cerez_izi.olcum.tarayici import alan_adi_bul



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

    baglanti.execute("""
                     CREATE TABLE IF NOT EXISTS takipciler (
    tarama_id INTEGER,
    durum TEXT,
    alan_adi TEXT,
    sirket TEXT,
    kategori TEXT,
    ulke TEXT
)

                     """)

    baglanti.commit()
    baglanti.close()

def tarama_kaydet(url, kategori, tarih, not_harfi, basarili, yol=VERITABANI_YOLU):
    baglanti = sqlite3.connect(yol)
    imlec =baglanti.execute(
        "INSERT INTO taramalar (url, kategori, tarih, not_harfi, basarili) VALUES (?, ?, ?, ?, ?)",

        (url, kategori, tarih, not_harfi, basarili),
    )
    tarama_id = imlec.lastrowid
    baglanti.commit()
    baglanti.close()
    return tarama_id


def taramalari_oku(yol=VERITABANI_YOLU):
    baglanti = sqlite3.connect(yol)
    satirlar = baglanti.execute("SELECT * FROM taramalar").fetchall()
    baglanti.close()
    return satirlar

def takipci_kaydet(tarama_id, durum, alan_adi, sirket, kategori, ulke, yol=VERITABANI_YOLU):
    baglanti = sqlite3.connect(yol)
    baglanti.execute(
        "INSERT INTO takipciler (tarama_id, durum, alan_adi, sirket, kategori, ulke) VALUES (?, ?, ?, ?, ?, ?)",
        (tarama_id, durum, alan_adi, sirket, kategori, ulke),
    )
    baglanti.commit()
    baglanti.close()

def sonucu_kaydet(json_yolu, kategori, yol=VERITABANI_YOLU, liste=None):
    # Satı'nın tarayıcısının ürettiği JSON dosyasını açıyoruz.
    with open(json_yolu, encoding="utf-8") as f:
        # JSON yazısını Python sözlüğüne çeviriyoruz.
        tarama = json.load(f)

    # Taramanın başarılı olup olmadığını "izin_yok" durumundan alıyoruz.
    # Veritabanında True/False yerine 1/0 tutuyoruz.
    basarili = 1 if tarama["durumlar"]["izin_yok"]["basarili"] else 0

    # Siteyi "taramalar" tablosuna ekliyoruz.
    # Not harfini henüz hesaplamadık (puanlama.py Faz 3'te), o yüzden boş (None) bırakıyoruz.
    tarama_id = tarama_kaydet(tarama["url"], kategori, tarama["tarih"], None, basarili, yol)

    # Şirket listesi dışarıdan verilmediyse diskten okuyoruz.
    # (3.357 dosya okuyacağı için birkaç saniye sürer, o yüzden bir kere okuyoruz.)
    if liste is None:
        liste = tracker_radar_oku()

    # Ziyaret edilen sitenin kendi alan adını buluyoruz (örn. "hurriyet.com.tr").
    # Sitenin kendisine giden istekler takipçi sayılmaz.
    site_alan_adi = alan_adi_bul(tarama["url"])

    # Üç durumu (izin_yok, reddet, kabul_et) sırayla geziyoruz.
    for durum, veri in tarama["durumlar"].items():
        # Aynı alan adı çok kez istek atabilir, her birini bir kere yazmak için listeliyoruz.
        gorulenler = set()
        # O durumdaki her isteği geziyoruz.
        for istek in veri["istekler"]:
            alan_adi = istek["alan_adi"]
            # Bu alan adını bu durumda zaten yazdıysak atla.

            # İstek sitenin kendi alan adına gidiyorsa takipçi değildir, atla.
            if sitenin_kendisi(alan_adi, site_alan_adi):
                continue


            if alan_adi in gorulenler:
                continue
            gorulenler.add(alan_adi)

            # Alan adından şirket ve kategoriyi buluyoruz.
            bilgi = takipci_bul(alan_adi, liste)
            # Kategoriler bir liste, veritabanına virgülle birleştirilmiş yazı olarak yazıyoruz.
            kategori_yazisi = ", ".join(bilgi["kategoriler"])

            # Takipçiyi "takipciler" tablosuna ekliyoruz. Ülke Faz 3'te gelecek (None).
            takipci_kaydet(tarama_id, durum, alan_adi, bilgi["sirket"], kategori_yazisi, None, yol)

    # Eklenen taramanın numarasını geri veriyoruz.
    return tarama_id