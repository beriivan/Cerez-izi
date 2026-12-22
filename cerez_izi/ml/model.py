# Takipçi sınıflandırma: Tracker Radar'da olmayan alan adı takipçi mi?
# Etiket: Reklam / İstatistik = 1, "Sayfanın çalışması için" = 0, diğerleri etiketsiz (tahmin edilecek).
import csv
import sys
from pathlib import Path

import numpy as np
from lightgbm import LGBMClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import precision_recall_fscore_support
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

# Aynı klasördeki elle listeyi içe aktarabilmek için
sys.path.append(str(Path(__file__).resolve().parent))

from elle_liste import ELLE_SIFIR

SAYI_OZELLIKLERI = ["site_sayisi", "istek_sayisi"]
IKILI_OZELLIKLER = ["piksel_benzeri", "kimlik_parametresi", "ucuncu_taraf_cerez"]


def etiket_cevir(kategori_grubu):
    """Reklam / İstatistik -> 1, Sayfanın çalışması için -> 0, diğerleri None (etiketsiz)."""
    if kategori_grubu in ("Reklam", "İstatistik"):
        return 1
    if kategori_grubu == "Sayfanın çalışması için":
        return 0
    return None


def csv_oku(dosya):
    """CSV dosyasını okur, her satırı sözlük yapar."""
    with open(dosya, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def ozellik_vektoru(satir):
    """Bir alan adının özellik satırını sayı listesine çevirir (sayılar log ile küçültülür)."""
    sayilar = [np.log1p(float(satir[ad])) for ad in SAYI_OZELLIKLERI]
    ikililer = [float(satir[ad]) for ad in IKILI_OZELLIKLER]
    return sayilar + ikililer


def veri_hazirla(ozellik_satirlari, etiket_satirlari, elle_sifir=ELLE_SIFIR):
    """Satırları eğitim (etiketli) ve tahmin (etiketsiz) olarak ayırır.

    Dönen: (egitim_alanlari, X, y, bilinmeyen_alanlar, X_bilinmeyen)
    """
    gruplar = {s["alan_adi"]: s["kategori_grubu"] for s in etiket_satirlari}
    egitim_alanlari, X, y = [], [], []
    bilinmeyen_alanlar, X_bilinmeyen = [], []
    for satir in ozellik_satirlari:
        alan = satir["alan_adi"]
        etiket = etiket_cevir(gruplar.get(alan, "Bilinmiyor"))
        # Tracker Radar etiketi yoksa ve elle listede varsa 0 sayılır
        if etiket is None and alan in elle_sifir:
            etiket = 0
        vektor = ozellik_vektoru(satir)
        if etiket is None:
            bilinmeyen_alanlar.append(alan)
            X_bilinmeyen.append(vektor)
        else:
            egitim_alanlari.append(alan)
            X.append(vektor)
            y.append(etiket)
    return egitim_alanlari, np.array(X), np.array(y), bilinmeyen_alanlar, np.array(X_bilinmeyen)


def modelleri_olustur():
    """Karşılaştırılacak iki model: lojistik regresyon ve LightGBM (ikisi de sınıf ağırlıklı)."""
    return {
        "Lojistik regresyon": make_pipeline(
            StandardScaler(), LogisticRegression(class_weight="balanced", max_iter=1000)),
        "LightGBM": LGBMClassifier(
            n_estimators=100, num_leaves=7, min_child_samples=3,
            class_weight="balanced", random_state=0, verbose=-1),
    }


def metrikleri_hesapla(y, tahmin):
    """İki sınıf için precision / recall / F1 ve makro F1 döndürür."""
    p, r, f, _ = precision_recall_fscore_support(y, tahmin, labels=[0, 1], zero_division=0)
    return {
        "precision_takipci": round(float(p[1]), 3), "recall_takipci": round(float(r[1]), 3),
        "f1_takipci": round(float(f[1]), 3),
        "precision_diger": round(float(p[0]), 3), "recall_diger": round(float(r[0]), 3),
        "f1_diger": round(float(f[0]), 3),
        "makro_f1": round(float(f.mean()), 3),
    }


def capraz_degerlendir(model, X, y, kat_sayisi=5):
    """Katmanlı çapraz doğrulamayla tahmin üretir ve metrikleri hesaplar."""
    # Az görülen sınıftan daha fazla kat kullanılamaz
    kat = min(kat_sayisi, int(np.bincount(y).min()))
    bolme = StratifiedKFold(n_splits=kat, shuffle=True, random_state=0)
    tahmin = cross_val_predict(model, X, y, cv=bolme)
    return metrikleri_hesapla(y, tahmin)


def sonuc_tablosu(X, y):
    """Her model ve 'hep takipçi de' temel çizgisi için metrik satırları döndürür."""
    satirlar = [dict(model="Temel çizgi: hepsine 'takipçi' de", **metrikleri_hesapla(y, np.ones_like(y)))]
    for ad, model in modelleri_olustur().items():
        satirlar.append(dict(model=ad, **capraz_degerlendir(model, X, y)))
    return satirlar


def tahmin_yap(model, X, y, bilinmeyen_alanlar, X_bilinmeyen):
    """Modeli tüm etiketli veriyle eğitir, etiketsiz alan adları için takipçi olasılığı üretir."""
    model.fit(X, y)
    olasiliklar = model.predict_proba(X_bilinmeyen)[:, 1]
    return [
        {"alan_adi": alan, "takipci_olasiligi": round(float(o), 3), "tahmin": int(o >= 0.5)}
        for alan, o in zip(bilinmeyen_alanlar, olasiliklar)
    ]


def csv_yaz(satirlar, dosya):
    """Sözlük listesini CSV'ye yazar (utf-8-sig: Excel'de Türkçe karakterler bozulmaz)."""
    with open(dosya, "w", encoding="utf-8-sig", newline="") as f:
        yazici = csv.DictWriter(f, fieldnames=list(satirlar[0].keys()))
        yazici.writeheader()
        yazici.writerows(satirlar)


if __name__ == "__main__":
    # Kullanım: python cerez_izi/ml/model.py
    from elle_liste import ELLE_SIFIR, ELLE_SIFIR_2

    kok = Path(__file__).resolve().parent.parent.parent
    ozellikler = csv_oku(kok / "data" / "ozellikler.csv")
    etiketler = csv_oku(kok / "data" / "ozellikler_etiketli.csv")

    # İki çalıştırma: ana sonuç (ilk liste) ve ikinci parti CDN'ler eklenmiş hali (_cdn2)
    calistirmalar = [
        ("ana", ELLE_SIFIR, ""),
        ("cdn2", ELLE_SIFIR | ELLE_SIFIR_2, "_cdn2"),
    ]
    for ad, elle_liste, ek in calistirmalar:
        print("=== Çalıştırma:", ad, "===")
        alanlar, X, y, bilinmeyenler, X_bilinmeyen = veri_hazirla(
            ozellikler, etiketler, elle_sifir=elle_liste
        )
        print("Etiketli alan adı:", len(y), "| takipçi (1):", int(y.sum()), "| diğer (0):", int(len(y) - y.sum()))
        print("Etiketsiz (tahmin edilecek):", len(bilinmeyenler))

        tablo = sonuc_tablosu(X, y)
        csv_yaz(tablo, kok / "data" / ("model_sonuclari" + ek + ".csv"))
        for satir in tablo:
            print(satir)

        # En yüksek makro F1'e sahip modelle tahmin yapılır
        en_iyi = max(tablo[1:], key=lambda s: s["makro_f1"])["model"]
        tahminler = tahmin_yap(modelleri_olustur()[en_iyi], X, y, bilinmeyenler, X_bilinmeyen)
        tahminler.sort(key=lambda t: -t["takipci_olasiligi"])
        csv_yaz(tahminler, kok / "data" / ("tahminler" + ek + ".csv"))
        print("Tahmin için kullanılan model:", en_iyi)
