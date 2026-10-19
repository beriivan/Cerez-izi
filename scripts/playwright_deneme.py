from playwright.sync_api import sync_playwright


def baslik_getir(url):
    """Verilen siteyi açar ve sayfa başlığını döndürür."""
    # sync_playwright() Playwright'ı başlatır; with bitince otomatik kapatır
    with sync_playwright() as p:
        # Chromium'u başlıksız (arayüzsüz) açıyoruz; ekranda pencere görünmez
        tarayici = p.chromium.launch(headless=True)

        # Her context temiz bir oturumdur (çerezler boş başlar).
        # İleride 3 durum için 3 ayrı context açacağız.
        baglam = tarayici.new_context()
        sayfa = baglam.new_page()

        # Siteye git; en fazla 30 sn bekle (milisaniye cinsinden)
        sayfa.goto(url, timeout=30000)

        baslik = sayfa.title()

        # İşimiz bitince tarayıcıyı kapatıyoruz
        tarayici.close()
        return baslik


if __name__ == "__main__":
    url = "https://www.wikipedia.org"
    try:
        print("Sayfa başlığı:", baslik_getir(url))
    except Exception as hata:
        # Site açılmazsa program çökmesin, hatayı yazsın
        print("Hata oluştu:", hata)
