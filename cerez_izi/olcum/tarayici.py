from playwright.sync_api import sync_playwright


def siteyi_ac(url, bekleme_sn=10):
    """Siteyi temiz bir tarayıcı oturumunda açar, bekler, sonucu döndürür."""
    # Sonuç sözlüğü: işlem başarısız olsa bile hep aynı şekilde döner
    sonuc = {"url": url, "basarili": False, "baslik": None, "hata": None}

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
            sonuc["basarili"] = True
            tarayici.close()
    except Exception as hata:
        # Site açılmazsa program çökmesin, hatayı sonuca yazsın
        sonuc["hata"] = str(hata)

    return sonuc


if __name__ == "__main__":
    # Dosya doğrudan çalıştırılınca bir deneme yapar
    print(siteyi_ac("https://www.metu.edu.tr"))
