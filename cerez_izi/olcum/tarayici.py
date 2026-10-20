import time

import tldextract
from playwright.sync_api import sync_playwright

# tldextract internetten liste indirmesin diye pakete gömülü listeyi kullanıyoruz
alan_adi_ayirici = tldextract.TLDExtract(suffix_list_urls=())


def alan_adi_bul(adres):
    """Adresten ana alan adını bulur: 'https://px.reklam.com/p?id=1' -> 'reklam.com'"""
    # Çerez alan adları '.reklam.com' diye noktayla başlar, noktayı atıyoruz
    adres = adres.lstrip(".")
    parca = alan_adi_ayirici(adres)
    # registered_domain boş dönerse (IP adresi gibi) adresin kendisini kullan
    return parca.top_domain_under_public_suffix or adres


def ucuncu_taraf_mi(cerez_alan_adi, site_url):
    """Çerez sitenin kendisine değil başka bir şirkete aitse True döner."""
    return alan_adi_bul(cerez_alan_adi) != alan_adi_bul(site_url)


def cerezleri_oku(baglam, site_url):
    """Tarayıcı oturumundaki çerezleri okuyup bölüm 5'teki JSON biçimine çevirir."""
    cerezler = []
    simdi = time.time()
    for c in baglam.cookies():
        # expires: bitiş zamanı (saniye). -1 ise oturum çerezi, tarayıcı kapanınca silinir
        bitis = c.get("expires", -1)
        if bitis > 0:
            sure_gun = round((bitis - simdi) / 86400)
        else:
            sure_gun = 0
        cerezler.append({
            "ad": c["name"],
            "alan_adi": c["domain"],
            "ucuncu_taraf": ucuncu_taraf_mi(c["domain"], site_url),
            "sure_gun": sure_gun,
        })
    return cerezler


def siteyi_ac(url, bekleme_sn=10):
    """Siteyi temiz bir tarayıcı oturumunda açar, bekler, sonucu döndürür."""
    # Sonuç sözlüğü: işlem başarısız olsa bile hep aynı şekilde döner
    sonuc = {"url": url, "basarili": False, "baslik": None, "cerezler": [], "hata": None}

    try:
        with sync_playwright() as p:
            # Tarayıcıyı arayüzsüz (görünmez) başlat
            tarayici = p.chromium.launch(headless=True)

            # new_context() temiz bir oturumdur: çerezler boş başlar
            baglam = tarayici.new_context()
            sayfa = baglam.new_page()

            # Siteye git, en fazla 30 saniye bekle
            sayfa.goto(url, timeout=30000)

            # Sitenin takipçi isteklerini yüklemesi için bekle (milisaniye cinsinden)
            sayfa.wait_for_timeout(bekleme_sn * 1000)

            sonuc["baslik"] = sayfa.title()
            # Tarayıcıyı kapatmadan ÖNCE çerezleri okuyoruz
            sonuc["cerezler"] = cerezleri_oku(baglam, url)
            sonuc["basarili"] = True
            tarayici.close()
    except Exception as hata:
        # Site açılmazsa program çökmesin, hatayı sonuca yazsın
        sonuc["hata"] = str(hata)

    return sonuc


if __name__ == "__main__":
    # Dosya doğrudan çalıştırılınca bir deneme yapar
    sonuc = siteyi_ac("https://www.metu.edu.tr")
    print("Başarılı:", sonuc["basarili"])
    print("Başlık:", sonuc["baslik"])
    print("Çerez sayısı:", len(sonuc["cerezler"]))
    for cerez in sonuc["cerezler"]:
        print(cerez)
    print("Hata:", sonuc["hata"])
