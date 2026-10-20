import time
from urllib.parse import parse_qsl, urlparse

import tldextract
from playwright.sync_api import sync_playwright

# tldextract internetten liste indirmesin diye pakete gömülü listeyi kullanıyoruz
alan_adi_ayirici = tldextract.TLDExtract(suffix_list_urls=())


def alan_adi_bul(adres):
    """Adresten ana alan adını bulur: 'https://px.reklam.com/p?id=1' -> 'reklam.com'"""
    # Çerez alan adları '.reklam.com' diye noktayla başlar, noktayı atıyoruz
    adres = adres.lstrip(".")
    parca = alan_adi_ayirici(adres)
    # Ana alan adı boş dönerse (IP adresi gibi) adresin kendisini kullan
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


def istegi_cevir(url, tur, yontem, ip, referrer):
    """Bir ağ isteğinin bilgilerini bölüm 5'teki JSON biçimine çevirir."""
    # Adresin '?' sonrasındaki kısmı: ?uid=a81f&dl=... -> {"uid": "a81f", "dl": "..."}
    parametreler = dict(parse_qsl(urlparse(url).query))
    return {
        "url": url,
        "alan_adi": alan_adi_bul(url),
        "ip": ip,
        "tur": tur,
        "yontem": yontem,
        "parametreler": parametreler,
        # POST gövdesi Faz 2'de eklenecek, şimdilik boş
        "govde_parametreleri": {},
        "referrer": referrer,
    }


def siteyi_ac(url, bekleme_sn=10):
    """Siteyi temiz bir tarayıcı oturumunda açar, bekler, sonucu döndürür."""
    # Sonuç sözlüğü: işlem başarısız olsa bile hep aynı şekilde döner
    sonuc = {
        "url": url,
        "basarili": False,
        "baslik": None,
        "cerezler": [],
        "istekler": [],
        "hata": None,
    }

    # Sayfa yüklenirken gelen her yanıt burada toplanacak
    istekler = []

    def yanit_geldi(yanit):
        """Playwright her yanıtta bu fonksiyonu kendisi çağırır."""
        try:
            istek = yanit.request
            # data: gibi internete çıkmayan adresleri atlıyoruz
            if not istek.url.startswith("http"):
                return
            # Sunucunun IP adresi; bazı yanıtlarda (önbellek gibi) bulunamayabilir
            adres = yanit.server_addr()
            ip = adres["ipAddress"] if adres else None
            referrer = istek.headers.get("referer")
            istekler.append(istegi_cevir(istek.url, istek.resource_type, istek.method, ip, referrer))
        except Exception:
            # Tek bir istekte sorun çıkarsa tüm taramayı bozmasın
            pass

    try:
        with sync_playwright() as p:
            # Tarayıcıyı arayüzsüz (görünmez) başlat
            tarayici = p.chromium.launch(headless=True)

            # new_context() temiz bir oturumdur: çerezler boş başlar
            baglam = tarayici.new_context()
            sayfa = baglam.new_page()

            # Dinleyiciyi siteye gitmeden ÖNCE bağlıyoruz, yoksa ilk istekleri kaçırırız
            sayfa.on("response", yanit_geldi)

            # Siteye git, en fazla 30 saniye bekle
            sayfa.goto(url, timeout=30000)

            # Sitenin takipçi isteklerini yüklemesi için bekle (milisaniye cinsinden)
            sayfa.wait_for_timeout(bekleme_sn * 1000)

            sonuc["baslik"] = sayfa.title()
            # Tarayıcıyı kapatmadan ÖNCE çerezleri ve istekleri alıyoruz
            sonuc["cerezler"] = cerezleri_oku(baglam, url)
            sonuc["istekler"] = istekler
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
    print("İstek sayısı:", len(sonuc["istekler"]))
    # Ekran dolmasın diye sadece ilk 10 isteği yazdırıyoruz
    for istek in sonuc["istekler"][:10]:
        print(istek["yontem"], istek["tur"], istek["alan_adi"], istek["ip"])
    print("Hata:", sonuc["hata"])
