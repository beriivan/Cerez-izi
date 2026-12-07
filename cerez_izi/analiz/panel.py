# Çerez İzi - Panel hesapları
# Görevi: tarama sonuçlarından panelde gösterilecek özet bilgileri çıkarmak.

import json
from pathlib import Path
import csv

from cerez_izi.analiz.takipci import durum_sirketleri
from cerez_izi.analiz.bilgi_turleri import durum_bilgi_sirketleri
from cerez_izi.analiz.puanlama import not_hesapla
from cerez_izi.olcum.tarayici import alan_adi_bul
from cerez_izi.analiz.takipci import durum_sirketleri, durum_takipcileri

def site_ozeti(tarama, liste):
    # Sitenin kendi alan adı (örn. hurriyet.com.tr): kendine giden istekler takipçi sayılmaz.
    site_alan_adi = alan_adi_bul(tarama["url"])
    durumlar = tarama["durumlar"]

    # Her durum için şirket sayısı; durum ölçülemediyse None (yani "yok").
    sayilar = {}
    for durum in ("izin_yok", "reddet", "kabul_et"):
        veri = durumlar[durum]
        if veri["basarili"]:
            sayilar[durum] = len(durum_takipcileri(veri["istekler"], site_alan_adi, liste))
        else:
            sayilar[durum] = None

    # "Reddet" sonrası hangi bilgi türleri gitti? Not hesabı bunu kullanıyor.
    if durumlar["reddet"]["basarili"]:
        reddet_bilgi = durum_bilgi_sirketleri(durumlar["reddet"]["istekler"], site_alan_adi, liste)
    else:
        reddet_bilgi = {}

    # Not: "izin yok" ölçülemediyse not veremeyiz, tire yazıyoruz.
    if durumlar["izin_yok"]["basarili"]:
        harf, nedenler = not_hesapla(sayilar["izin_yok"], sayilar["reddet"], set(reddet_bilgi))
    else:
        harf = "—"
        # Geniş sayı: reklam olsun olmasın, hiçbir şeye tıklamadan istek giden bütün üçüncü taraflar.
    if durumlar["izin_yok"]["basarili"]:
        ucuncu_taraf = len(durum_sirketleri(durumlar["izin_yok"]["istekler"], site_alan_adi, liste))
    else:
        ucuncu_taraf = None
    # Panelde tabloya dizeceğimiz özet.
    return {
        "site": site_alan_adi,
        "izin_yok": sayilar["izin_yok"],
        "reddet": sayilar["reddet"],
        "kabul_et": sayilar["kabul_et"],
        "not": harf,
        "ucuncu_taraf": ucuncu_taraf,
    }


def tum_siteler_ozeti(klasor, liste):
    # Her sitenin özetini bu listede topluyoruz.
    ozetler = []

    # Klasördeki .json dosyalarını sırayla açıyoruz.
    for dosya in sorted(Path(klasor).glob("*.json")):
        with open(dosya, encoding="utf-8") as f:
            tarama = json.load(f)
        # Her dosyanın tek satırlık özetini listeye ekliyoruz.
        ozetler.append(site_ozeti(tarama, liste))

    return ozetler


def panel_kartlari(ozetler):
    # sayaçları 0'dan başlatıyoruz
    olculen = 0
    takipli = 0
    reddet_olculen = 0
    reddet_takipli = 0
    toplam_sirket = 0
    ucuncu_tarafli = 0  # YENİ

    for ozet in ozetler:
        # YENİ: sayı 0'dan büyükse bu site üçüncü tarafa istek yapmış demektir.
        if ozet.get("ucuncu_taraf"):
            ucuncu_tarafli += 1

        # "İzin yok" ölçülebildiyse bu siteyi sayıyoruz (None = ölçülemedi).
        if ozet["izin_yok"] is not None:
            olculen += 1
            toplam_sirket += ozet["izin_yok"]
            if ozet["izin_yok"] > 0:
                takipli += 1

        if ozet["reddet"] is not None:
            reddet_olculen += 1
            if ozet["reddet"] > 0:
                reddet_takipli += 1

    # Hiç site ölçülmediyse 0'a bölmeyelim, ortalama 0 olsun.
    if olculen > 0:
        ortalama = toplam_sirket / olculen
    else:
        ortalama = 0

    return {
        "olculen_site": olculen,
        "takipli_site": takipli,
        "reddet_olculen_site": reddet_olculen,
        "reddet_takipli_site": reddet_takipli,
        "ortalama_sirket": round(ortalama, 1),
        "ucuncu_tarafli_site": ucuncu_tarafli,  # YENİ
    }
def yuzde_hesapla(parca,butun):
    #Bütün 0 ise (hiç site yoksa) 0'a bölme hatası olmasın ,0 döndürüyoruz.
    if butun==0:
        return 0
    return round(100*parca/butun)


def kategorileri_oku(yol):
    # Her sitenin alan adını kategorisiyle eşleyen sözlük.
    kategoriler = {}

    # CSV'yi açıyoruz; DictReader her satırı {"url": ..., "kategori": ...} sözlüğü yapar.
    with open(yol, encoding="utf-8", newline="") as f:
        for satir in csv.DictReader(f):
            # "https://www.hurriyet.com.tr" -> "hurriyet.com.tr" (JSON'daki site adıyla aynı olsun).
            kategoriler[alan_adi_bul(satir["url"])] = satir["kategori"]

    return kategoriler

def kategori_ozeti(ozetler, kategoriler):
    # Her kategori için ölçülen ve takipli site sayısını burada topluyoruz.
    sonuc = {}

    for ozet in ozetler:
        # Sitenin kategorisini sözlükten buluyoruz; bulunamazsa "diger" deriz.
        kategori = kategoriler.get(ozet["site"], "diger")

        # Kategori ilk kez görülüyorsa sayaçlarını sıfırdan açıyoruz.
        if kategori not in sonuc:
            sonuc[kategori] = {"olculen": 0, "takipli": 0}

        # "İzin yok" ölçülebildiyse siteyi sayıyoruz; takipçi varsa "takipli" de artıyor.
        if ozet["izin_yok"] is not None:
            sonuc[kategori]["olculen"] += 1
            if ozet["izin_yok"] > 0:
                sonuc[kategori]["takipli"] += 1

    return sonuc

