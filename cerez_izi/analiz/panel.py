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
from cerez_izi.analiz.takipci import kategori_grubu, sitenin_kendisi, takipci_bul

# Bir sayfa açılınca en az bu kadar istek bekliyoruz. Daha azsa sayfa yüklenmemiş demektir
# (site taramayı engellemiş olabilir). 22 Aralık taramasında engelleyen siteler 1-6 istekte kaldı,
# düzgün açılan bütün siteler 15'ten fazla istek yaptı.
EN_AZ_ISTEK = 10


def az_istekleri_isaretle(tarama):
    # Neredeyse hiç yüklenmeyen durumları "ölçülemedi" yapar; yoksa takipçi görünmediği için A notu alırlar.
    # Dosyayı değiştirmez, yalnızca bellekteki sözlüğü değiştirir.
    for veri in tarama["durumlar"].values():  # üç durumu tek tek geziyoruz
        if veri["basarili"] and len(veri["istekler"]) < EN_AZ_ISTEK:
            veri["basarili"] = False
            veri["az_istek"] = True  # uyarı yazısında nedenini söyleyebilmek için
    return tarama


def olcum_uyarisi(tarama, durum, durum_adi):
    # Ölçülemeyen durum için kullanıcıya gösterilecek açıklamayı hazırlar.
    izin_yok = tarama["durumlar"]["izin_yok"]
    if izin_yok.get("az_istek"):
        return "Bu site ölçülemedi: sayfa neredeyse hiç yüklenmedi. Site otomatik taramayı engellemiş olabilir."
    if not izin_yok["basarili"]:
        return "Bu site ölçülemedi: site tarama sırasında açılamadı."
    if tarama["durumlar"][durum].get("az_istek"):
        return f"\"{durum_adi}\" durumu ölçülemedi: sayfa neredeyse hiç yüklenmedi."
    # .get(..., {}) eski taramalarda "pencere" bilgisi yoksa hata vermesin diye
    if tarama.get("pencere", {}).get("pencere_turu") == "yok":
        return (f"Tarama sırasında bu sitede çerez penceresi görülmedi, bu yüzden \"{durum_adi}\" durumu ölçülemedi. "
                "\"Hiçbir şey yapmadan\" sonuçlarına bakabilirsiniz.")
    return (f"Çerez penceresinde \"{durum_adi}\" butonu bulunamadı, bu yüzden bu durum ölçülemedi. "
            "\"Hiçbir şey yapmadan\" sonuçlarına bakabilirsiniz.")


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


def tum_siteler_ozeti(klasor, liste, siteler=None):
    # siteler verilirse yalnızca o listedeki siteler sayılır (deneme taramaları karışmasın diye).
    # Her sitenin özetini bu listede topluyoruz.
    ozetler = []

    # Klasördeki .json dosyalarını sırayla açıyoruz.
    for dosya in sorted(Path(klasor).glob("*.json")):
        with open(dosya, encoding="utf-8") as f:
            tarama = json.load(f)
        # Site listede yoksa bu dosyayı atla, sonrakine geç.
        if siteler is not None and alan_adi_bul(tarama["url"]) not in siteler:
            continue
        tarama = az_istekleri_isaretle(tarama)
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


def kime_gidiyor(istekler, site_alan_adi, liste):
    # Bir sitedeki istekleri "kime gitti?" sorusuna göre beş gruba ayırıp sayar.
    sayilar = {"Sitenin kendisi": 0, "Reklam şirketleri": 0, "İstatistik şirketleri": 0,
               "Diğer şirketler": 0, "Bilinmeyen": 0}
    for istek in istekler:
        alan_adi = istek["alan_adi"]
        if sitenin_kendisi(alan_adi, site_alan_adi):
            sayilar["Sitenin kendisi"] += 1
            continue  # bu istek bitti, sıradakine geç
        grup = kategori_grubu(takipci_bul(alan_adi, liste)["kategoriler"])
        if grup == "Reklam":
            sayilar["Reklam şirketleri"] += 1
        elif grup == "İstatistik":
            sayilar["İstatistik şirketleri"] += 1
        elif grup == "Bilinmiyor":  # listede yok ya da ne iş yaptığı yazmıyor
            sayilar["Bilinmeyen"] += 1
        else:  # sosyal medya, ödeme, CDN gibi
            sayilar["Diğer şirketler"] += 1
    return sayilar


def tum_sitelerde_kime_gidiyor(klasor, liste, siteler):
    # Listedeki bütün sitelerin "hiçbir şeye tıklamadan" giden isteklerini gruplara göre toplar.
    toplam = {}
    for dosya in sorted(Path(klasor).glob("*.json")):
        with open(dosya, encoding="utf-8") as f:
            tarama = json.load(f)
        site = alan_adi_bul(tarama["url"])
        if site not in siteler:  # deneme taramalarını sayma
            continue
        veri = az_istekleri_isaretle(tarama)["durumlar"]["izin_yok"]
        if not veri["basarili"]:  # ölçülemeyen siteyi sayma
            continue
        for grup, sayi in kime_gidiyor(veri["istekler"], site, liste).items():
            toplam[grup] = toplam.get(grup, 0) + sayi  # .get(grup, 0): grup ilk kez geldiyse 0'dan başla
    return toplam
