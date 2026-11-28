# Çerez İzi - Panel hesapları
# Görevi: tarama sonuçlarından panelde gösterilecek özet bilgileri çıkarmak.

import json
from pathlib import Path

from cerez_izi.analiz.takipci import durum_sirketleri
from cerez_izi.analiz.bilgi_turleri import durum_bilgi_sirketleri
from cerez_izi.analiz.puanlama import not_hesapla
from cerez_izi.olcum.tarayici import alan_adi_bul


def site_ozeti(tarama, liste):
    # Sitenin kendi alan adı (örn. hurriyet.com.tr): kendine giden istekler takipçi sayılmaz.
    site_alan_adi = alan_adi_bul(tarama["url"])
    durumlar = tarama["durumlar"]

    # Her durum için şirket sayısı; durum ölçülemediyse None (yani "yok").
    sayilar = {}
    for durum in ("izin_yok", "reddet", "kabul_et"):
        veri = durumlar[durum]
        if veri["basarili"]:
            sayilar[durum] = len(durum_sirketleri(veri["istekler"], site_alan_adi, liste))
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

    # Panelde tabloya dizeceğimiz özet.
    return {
        "site": site_alan_adi,
        "izin_yok": sayilar["izin_yok"],
        "reddet": sayilar["reddet"],
        "kabul_et": sayilar["kabul_et"],
        "not": harf,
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
