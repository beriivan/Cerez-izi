# Faz 3 deneme taraması: siteler.csv'den her kategoriden ilk N siteyi üç durumda tarar.
# Sonuçlar data/sonuclar/deneme30/ içine yazılır, özet tablo ozet.csv olur.
# Her site AYRI bir süreçte, süre sınırıyla taranır: bir site takılırsa tüm tarama kilitlenmez.
# Kullanım:  python scripts/toplu_tarama.py      (kategori başına 6 site = 30 site)
#            python scripts/toplu_tarama.py 2    (kategori başına 2 site = 10 site)
import csv
import json
import os
import random
import subprocess
import sys
import time
from pathlib import Path

# Proje kök klasörü: bu dosya scripts/ içinde, bir klasör yukarısı kök
KOK_KLASOR = Path(__file__).resolve().parent.parent
# cerez_izi/olcum klasörünü import edebilmek için yola ekliyoruz
sys.path.append(str(KOK_KLASOR / "cerez_izi" / "olcum"))

from tarayici import SONUC_KLASORU, alan_adi_bul, bos_durum, json_kaydet
from uc_durum import DURUMLAR, siteyi_uc_durumda_tara, uc_durumlu_json_yap

SITE_LISTESI = KOK_KLASOR / "data" / "siteler.csv"
DENEME_KLASORU = SONUC_KLASORU / "deneme30"

# Bir site için en fazla bekleme süresi (saniye). Dolarsa site "zaman aşımı" diye kaydedilir.
SITE_SURE_SINIRI_SN = 300


def siteleri_oku(dosya=SITE_LISTESI):
    """siteler.csv dosyasını okur, her satırı bir sözlük yapar (url, kategori, tur)."""
    # utf-8-sig: Excel'in başa eklediği gizli işareti de temizler
    with open(dosya, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def siteleri_sec(satirlar, kategori_basina=6):
    """Her kategoriden dosyadaki sırayla ilk 'kategori_basina' siteyi seçer."""
    secilen = []
    sayac = {}
    for satir in satirlar:
        kategori = satir["kategori"]
        if sayac.get(kategori, 0) < kategori_basina:
            secilen.append(satir)
            sayac[kategori] = sayac.get(kategori, 0) + 1
    return secilen


def ozet_satiri_yap(veri, kategori):
    """Bir sitenin JSON sonucundan özet tablonun tek satırını çıkarır."""
    durumlar = veri["durumlar"]
    izinler = []
    for durum in DURUMLAR:
        for izin in durumlar[durum].get("izin_istekleri", []):
            if izin not in izinler:
                izinler.append(izin)
    return {
        "kategori": kategori,
        "url": veri["url"],
        "pencere_turu": veri.get("pencere", {}).get("pencere_turu", ""),
        "izin_yok_basarili": durumlar["izin_yok"]["basarili"],
        "reddet_buton": durumlar["reddet"].get("buton_yontemi", "-"),
        "kabul_buton": durumlar["kabul_et"].get("buton_yontemi", "-"),
        "tcf_var": any(durumlar[d].get("tcf") for d in DURUMLAR),
        "izinler": "+".join(sorted(izinler)),
        "istek_izin_yok": len(durumlar["izin_yok"]["istekler"]),
        "istek_reddet": len(durumlar["reddet"]["istekler"]),
        "istek_kabul": len(durumlar["kabul_et"]["istekler"]),
        # Hata metni uzun olabilir, tabloyu şişirmemek için kısaltıyoruz
        "hata": (veri.get("hata") or "")[:80].replace("\n", " "),
    }


def ozetleri_topla(siteler, klasor=DENEME_KLASORU):
    """Taranmış sitelerin JSON dosyalarını okuyup özet satırlarını toplar."""
    satirlar = []
    for site in siteler:
        dosya = Path(klasor) / (alan_adi_bul(site["url"]) + ".json")
        if not dosya.exists():
            continue
        with open(dosya, encoding="utf-8") as f:
            veri = json.load(f)
        satirlar.append(ozet_satiri_yap(veri, site["kategori"]))
    return satirlar


def ozeti_say(satirlar):
    """Özet satırlarından genel sayıları çıkarır.

    Hata veren siteler buton sayımına girmez: zaman aşımında 'bulunamadı' yazar
    ama gerçek neden buton değil, sayfanın açılmamasıdır.
    """
    temiz = [s for s in satirlar if not s["hata"]]
    return {
        "toplam": len(satirlar),
        "hatali": len(satirlar) - len(temiz),
        "reddet_bulundu": sum(1 for s in temiz if s["reddet_buton"] != "bulunamadi"),
        "kabul_bulundu": sum(1 for s in temiz if s["kabul_buton"] != "bulunamadi"),
        "tcf_var": sum(1 for s in satirlar if s["tcf_var"]),
    }


def pencere_turlerini_say(satirlar):
    """Özet satırlarında her pencere türünden kaç site olduğunu sayar."""
    sayac = {}
    for s in satirlar:
        tur = s.get("pencere_turu") or "bos"
        sayac[tur] = sayac.get(tur, 0) + 1
    return sayac


def ozet_yaz(satirlar, dosya):
    """Özet satırlarını CSV dosyasına yazar (utf-8-sig: Excel'de Türkçe karakterler bozulmaz)."""
    if not satirlar:
        return
    with open(dosya, "w", encoding="utf-8-sig", newline="") as f:
        yazici = csv.DictWriter(f, fieldnames=list(satirlar[0].keys()))
        yazici.writeheader()
        yazici.writerows(satirlar)


def sonuc_dosyasi_yolu(url, klasor):
    """Bir sitenin sonuç dosyasının yolunu verir: <klasör>/<alan adı>.json"""
    return Path(klasor) / (alan_adi_bul(url) + ".json")


def hata_kaydi_yaz(url, klasor, hata):
    """Taranamayan site için boş durumlar ve hata metni olan bir sonuç dosyası yazar."""
    durumlar = {durum: bos_durum() for durum in DURUMLAR}
    # Reddet/kabul durumlarında ölçüm yapılmadığı için buton bulunamadı sayılır
    durumlar["reddet"]["buton_yontemi"] = "bulunamadi"
    durumlar["kabul_et"]["buton_yontemi"] = "bulunamadi"
    veri = uc_durumlu_json_yap(url, durumlar, hata)
    return json_kaydet(veri, klasor)


def tarayici_artiklarini_temizle():
    """Süreç öldürülünce açık kalmış olabilecek Playwright Chrome'larını kapatır (sadece Windows).

    Sadece 'ms-playwright' klasöründeki tarayıcılar kapatılır, normal Chrome'a dokunulmaz.
    """
    if sys.platform != "win32":
        return
    os.system(
        'powershell -NoProfile -Command "Get-Process | '
        "Where-Object { $_.Path -like '*ms-playwright*' } | Stop-Process -Force\""
    )


def siteyi_sinirli_surede_tara(url, klasor, sure_sn=SITE_SURE_SINIRI_SN):
    """Siteyi AYRI bir Python sürecinde tarar. Süre dolarsa süreç öldürülür,
    site zaman aşımı olarak kaydedilir ve tarama bir sonraki siteye geçer.

    Döndürdüğü değer: "tamam", "zaman_asimi" veya "cokme".
    """
    komut = [sys.executable, str(Path(__file__).resolve()), "--tek", url, str(klasor)]
    try:
        subprocess.run(komut, timeout=sure_sn)
    except subprocess.TimeoutExpired:
        tarayici_artiklarini_temizle()
        hata_kaydi_yaz(url, klasor, "Zaman aşımı: site %d saniyede taranamadı" % sure_sn)
        return "zaman_asimi"
    # Süreç bittiği halde dosya yoksa tarama yarıda çökmüştür
    if not sonuc_dosyasi_yolu(url, klasor).exists():
        tarayici_artiklarini_temizle()
        hata_kaydi_yaz(url, klasor, "Tarama süreci sonuç yazmadan kapandı")
        return "cokme"
    return "tamam"


def main():
    # Ayrı süreç olarak çağrıldıysa sadece tek siteyi tarar: --tek <url> <klasör>
    if len(sys.argv) > 1 and sys.argv[1] == "--tek":
        siteyi_uc_durumda_tara(sys.argv[2], klasor=Path(sys.argv[3]))
        return

    kategori_basina = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    siteler = siteleri_sec(siteleri_oku(), kategori_basina)
    print("Taranacak site sayısı:", len(siteler))
    DENEME_KLASORU.mkdir(parents=True, exist_ok=True)

    for sira, site in enumerate(siteler, start=1):
        url = site["url"]
        if sonuc_dosyasi_yolu(url, DENEME_KLASORU).exists():
            print("[%d/%d] atlandı (zaten var): %s" % (sira, len(siteler), url))
            continue
        print("[%d/%d] taranıyor: %s" % (sira, len(siteler), url))
        durum = siteyi_sinirli_surede_tara(url, DENEME_KLASORU)
        if durum == "zaman_asimi":
            print("   ZAMAN AŞIMI: %d saniyede bitmedi, kaydedildi, sonraki siteye geçiliyor" % SITE_SURE_SINIRI_SN)
        elif durum == "cokme":
            print("   HATA: tarama süreci sonuç yazmadan kapandı, kaydedildi")
        # Etik kural: siteler arası 5-10 sn bekleme
        time.sleep(random.uniform(5, 10))

    satirlar = ozetleri_topla(siteler)
    ozet_yaz(satirlar, DENEME_KLASORU / "ozet.csv")
    sayilar = ozeti_say(satirlar)

    print()
    for s in satirlar:
        print(
            s["kategori"], "|", s["url"], "| reddet:", s["reddet_buton"],
            "| kabul:", s["kabul_buton"], "| tcf:", s["tcf_var"],
            "| izin:", s["izinler"] or "-", "| hata:", "var" if s["hata"] else "-",
        )
    print()
    temiz = sayilar["toplam"] - sayilar["hatali"]
    print("Taranan site:", sayilar["toplam"])
    print("Hata veren site:", sayilar["hatali"])
    print("Reddet butonu bulunan:", sayilar["reddet_bulundu"], "/", temiz, "(hatasız siteler içinde)")
    print("Kabul butonu bulunan:", sayilar["kabul_bulundu"], "/", temiz, "(hatasız siteler içinde)")
    print("TCF kullanan site:", sayilar["tcf_var"])
    print("Pencere türleri:", pencere_turlerini_say(satirlar))
    print("Özet tablo:", DENEME_KLASORU / "ozet.csv")


if __name__ == "__main__":
    main()
