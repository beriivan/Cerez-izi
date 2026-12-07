# Çerez İzi - Etiketleme
# Görevi: her alan adının yanına şirketini ve grubunu yazmak.

import csv

from cerez_izi.analiz.takipci import tracker_radar_oku,takipci_bul,kategori_grubu


def alan_adlarini_etiketle(alan_adlari,liste):
    satirlar=[]
    for alan_adi in alan_adlari:
        bilgi=takipci_bul(alan_adi,liste)
        satirlar.append({
            "alan_adi":alan_adi,
            "sirket":bilgi["sirket"] or "Bilinmiyor",
            "kategori_grubu":kategori_grubu(bilgi["kategoriler"]),
        })
    return satirlar


if __name__=="__main__":
    with open("data/sonuclar/ozellikler.csv",encoding="utf-8-sig",newline="") as f:
        alan_adlari=[satir["alan_adi"] for satir in csv.DictReader(f)]
        satirlar =alan_adlarini_etiketle(alan_adlari,tracker_radar_oku())
        # Yeni dosyayı yazmak için açıyoruz ("w" = write, yazma)
        with open("data/sonuclar/ozellikler_etiketli.csv", "w", encoding="utf-8", newline="") as f:
            yazici = csv.DictWriter(f, fieldnames=["alan_adi", "sirket", "kategori_grubu"])  # sütun adları
            yazici.writeheader()  # en üste başlık satırını yaz
            yazici.writerows(satirlar)  # bütün satırları yaz

        sayilar = {}  # çetele: her gruptan kaç tane var
        for satir in satirlar:  # satırları tek tek geziyoruz
            grup = satir["kategori_grubu"]  # bu satırın grubu
            sayilar[grup] = sayilar.get(grup, 0) + 1  # şimdiki sayıyı al (yoksa 0), 1 ekle
        print("Toplam:", len(satirlar))  # kaç adres işlendi
        print(sayilar)  # grup sayıları




