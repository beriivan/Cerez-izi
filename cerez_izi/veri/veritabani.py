# Çerez İzi - Veritabanı
# Görevi: tarama sonuçlarını SQLite veritabanına yazmak ve okumak.
import json
import sqlite3
from pathlib import Path

import geoip2.database

from cerez_izi.analiz.bilgi_turleri import anahtar_turu_bul, durum_bilgi_sirketleri, izin_adlari_bul
from cerez_izi.analiz.panel import az_istekleri_isaretle, kategorileri_oku
from cerez_izi.analiz.puanlama import not_hesapla
from cerez_izi.analiz.takipci import takipci_bul, tracker_radar_oku, sitenin_kendisi, durum_takipcileri
from cerez_izi.analiz.tcf import AMAC_ADLARI, OZEL_OZELLIK_ADLARI, tcf_adlari
from cerez_izi.analiz.ulke import ULKE_DOSYASI, ulke_bul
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

    # Hangi şirkete hangi bilgi türü gitti? anahtar: parametrenin ADI (değeri gizlilik için yazılmaz)
    baglanti.execute("""CREATE TABLE IF NOT EXISTS paylasilan_bilgiler (
        tarama_id INTEGER, durum TEXT, alan_adi TEXT, sirket TEXT, bilgi_turu TEXT, anahtar TEXT)""")
    # Sitenin izin kaydı. tur: "amac" veya "ozel_ozellik"
    baglanti.execute("""CREATE TABLE IF NOT EXISTS tcf_izinleri (
        tarama_id INTEGER, durum TEXT, tur TEXT, numara INTEGER, ad TEXT)""")
    # Sitenin istediği tarayıcı izinleri (konum, bildirim...)
    baglanti.execute("""CREATE TABLE IF NOT EXISTS tarayici_izinleri (
        tarama_id INTEGER, durum TEXT, izin TEXT)""")
    # Bulunan sorunlar
    baglanti.execute("""CREATE TABLE IF NOT EXISTS bulgular (
        tarama_id INTEGER, tur TEXT, aciklama TEXT, ciddiyet TEXT)""")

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

def bulgulari_bul(izin_yok_sayisi, reddet_sayisi, reddet_bilgi_turleri):
    # Puanlama kurallarına uyan sorunları (tür, açıklama, ciddiyet) olarak listeler. None = ölçülemedi.
    bulgular = []
    if izin_yok_sayisi:  # None ya da 0 ise bulgu yok
        bulgular.append(("izinsiz_takip", f"Hiçbir şeye tıklamadan {izin_yok_sayisi} takipçi şirkete istek gitti.", "ciddi"))
    if reddet_sayisi:
        bulgular.append(("ret_sonrasi_takip", f"\"Reddet\" sonrası {reddet_sayisi} takipçi şirkete istek gitti (olası ihlal).", "ciddi"))
    if "kimlik" in reddet_bilgi_turleri or "sayfa" in reddet_bilgi_turleri:
        bulgular.append(("ret_sonrasi_bilgi", "\"Reddet\" sonrası kimlik veya sayfa bilgisi gönderildi (olası ihlal).", "ciddi"))
    return bulgular


def sonucu_kaydet(json_yolu, kategori, yol=VERITABANI_YOLU, liste=None, okuyucu=None):
    # Bir tarama JSON'unu okuyup altı tabloya birden yazar.
    # okuyucu: IP -> ülke dosyası; verilmezse ülke sütunu boş kalır.
    with open(json_yolu, encoding="utf-8") as f:
        tarama = az_istekleri_isaretle(json.load(f))  # neredeyse hiç yüklenmeyen durumlar "ölçülemedi" sayılır

    # Şirket listesi dışarıdan verilmediyse diskten okuyoruz (3.357 dosya, birkaç saniye sürer).
    if liste is None:
        liste = tracker_radar_oku()
    site_alan_adi = alan_adi_bul(tarama["url"])
    izin_yok, reddet = tarama["durumlar"]["izin_yok"], tarama["durumlar"]["reddet"]

    # 1) Not ve bulgular: ölçülemeyen durumun sayısı None kalır
    izin_yok_sayisi, reddet_sayisi, reddet_bilgi, not_harfi = None, None, set(), None
    if reddet["basarili"]:
        reddet_sayisi = len(durum_takipcileri(reddet["istekler"], site_alan_adi, liste))
        reddet_bilgi = set(durum_bilgi_sirketleri(reddet["istekler"], site_alan_adi, liste))
    if izin_yok["basarili"]:
        izin_yok_sayisi = len(durum_takipcileri(izin_yok["istekler"], site_alan_adi, liste))
        not_harfi, nedenler = not_hesapla(izin_yok_sayisi, reddet_sayisi, reddet_bilgi)

    basarili = 1 if izin_yok["basarili"] else 0  # veritabanında True/False yerine 1/0 tutuyoruz
    tarama_id = tarama_kaydet(tarama["url"], kategori, tarama["tarih"], not_harfi, basarili, yol)

    # 2) Öteki tabloların satırlarını önce listelerde topluyoruz, sonra hepsini bir kerede yazıyoruz (çok daha hızlı).
    takipciler, bilgiler, tcf_satirlari, izinler = [], [], [], []
    for durum, veri in tarama["durumlar"].items():
        gorulenler = set()  # bir alan adını / bilgiyi bu durumda bir kere yazmak için
        for istek in veri["istekler"]:
            alan_adi = istek["alan_adi"]
            if sitenin_kendisi(alan_adi, site_alan_adi):  # sitenin kendisi takipçi değildir
                continue
            bilgi = takipci_bul(alan_adi, liste)
            if alan_adi not in gorulenler:
                gorulenler.add(alan_adi)
                ulke = ulke_bul(istek["ip"], okuyucu) if okuyucu and istek.get("ip") else None
                takipciler.append((tarama_id, durum, alan_adi, bilgi["sirket"], ", ".join(bilgi["kategoriler"]), ulke))
            # Adres satırındaki ve gövdedeki parametre adlarına bakıyoruz
            for anahtar in list(istek.get("parametreler") or {}) + list(istek.get("govde_parametreleri") or {}):
                tur = anahtar_turu_bul(anahtar)
                if tur and (alan_adi, anahtar) not in gorulenler:
                    gorulenler.add((alan_adi, anahtar))
                    bilgiler.append((tarama_id, durum, alan_adi, bilgi["sirket"], tur, anahtar))

        tcf = veri.get("tcf") or {}  # site TCF kullanmıyorsa boş sözlük
        for tur, alan, adlar in (("amac", "amaclar", AMAC_ADLARI), ("ozel_ozellik", "ozel_ozellikler", OZEL_OZELLIK_ADLARI)):
            numaralar = tcf.get(alan, [])
            for numara, ad in zip(numaralar, tcf_adlari(numaralar, adlar)):
                tcf_satirlari.append((tarama_id, durum, tur, numara, ad))
        for izin in izin_adlari_bul(veri.get("izin_istekleri") or []):
            izinler.append((tarama_id, durum, izin))

    bulgular = [(tarama_id,) + b for b in bulgulari_bul(izin_yok_sayisi, reddet_sayisi, reddet_bilgi)]

    # 3) executemany: listedeki bütün satırları tek seferde yazar
    baglanti = sqlite3.connect(yol)
    baglanti.executemany("INSERT INTO takipciler VALUES (?, ?, ?, ?, ?, ?)", takipciler)
    baglanti.executemany("INSERT INTO paylasilan_bilgiler VALUES (?, ?, ?, ?, ?, ?)", bilgiler)
    baglanti.executemany("INSERT INTO tcf_izinleri VALUES (?, ?, ?, ?, ?)", tcf_satirlari)
    baglanti.executemany("INSERT INTO tarayici_izinleri VALUES (?, ?, ?)", izinler)
    baglanti.executemany("INSERT INTO bulgular VALUES (?, ?, ?, ?)", bulgular)
    baglanti.commit()
    baglanti.close()
    return tarama_id


def tum_sonuclari_kaydet(klasor, siteler_csv, yol=VERITABANI_YOLU, liste=None):
    # siteler.csv'deki sitelerin bütün taramalarını veritabanına BAŞTAN yazar (eski satırları siler).
    if liste is None:
        liste = tracker_radar_oku()
    kategoriler = kategorileri_oku(siteler_csv)
    okuyucu = geoip2.database.Reader(ULKE_DOSYASI) if ULKE_DOSYASI.exists() else None

    veritabani_olustur(yol)
    baglanti = sqlite3.connect(yol)
    for tablo in ("taramalar", "takipciler", "paylasilan_bilgiler", "tcf_izinleri", "tarayici_izinleri", "bulgular"):
        baglanti.execute(f"DELETE FROM {tablo}")  # aynı site iki kere yazılmasın
    baglanti.commit()
    baglanti.close()

    adet = 0
    for dosya in sorted(Path(klasor).glob("*.json")):
        with open(dosya, encoding="utf-8") as f:
            site = alan_adi_bul(json.load(f)["url"])
        if site in kategoriler:  # deneme taramalarını yazma
            sonucu_kaydet(dosya, kategoriler[site], yol, liste, okuyucu)
            adet += 1
    return adet


# Çalıştırmak için:  python -m cerez_izi.veri.veritabani
if __name__ == "__main__":
    print(tum_sonuclari_kaydet(KOK_KLASOR / "data" / "sonuclar", KOK_KLASOR / "data" / "siteler.csv"), "site kaydedildi.")
