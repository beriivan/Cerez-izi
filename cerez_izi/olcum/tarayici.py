import json
import time
from datetime import datetime
from pathlib import Path
from urllib.parse import parse_qsl, urlparse

import tldextract
from playwright.sync_api import sync_playwright

# Proje kök klasörü: bu dosya cerez_izi/olcum/ içinde, üç klasör yukarısı kök
KOK_KLASOR = Path(__file__).resolve().parent.parent.parent
SONUC_KLASORU = KOK_KLASOR / "data" / "sonuclar"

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


def ic_json_ac(deger):
    """Değer içinde JSON metni/sözlük varsa sözlüğe açar; değilse None döner."""
    if isinstance(deger, dict):
        return deger or None
    if not isinstance(deger, str):
        return None
    metin = deger.strip()
    if not metin.startswith(("{", "[")):
        return None
    try:
        veri = json.loads(metin)
    except ValueError:
        return None
    # Toplu gönderimlerde (liste) ilk kaydın anahtarlarına bakıyoruz
    if isinstance(veri, list) and veri and isinstance(veri[0], dict):
        veri = veri[0]
    if isinstance(veri, dict) and veri:
        return veri
    return None


def deger_kisalt(deger):
    """Değeri metne çevirir, dosya şişmesin diye 200 karaktere kısaltır."""
    if not isinstance(deger, str):
        deger = json.dumps(deger, ensure_ascii=False)
    return deger[:200]


def govde_parametreleri_bul(govde_metni):
    """POST gövdesindeki anahtar-değer çiftlerini sözlük yapar (JSON veya form ise).

    Değeri JSON olan anahtarlar bir seviye açılır: ids -> ids.uid, ids.sid ...
    """
    if not govde_metni:
        return {}

    sozluk = {}
    try:
        veri = json.loads(govde_metni)
        # Toplu gönderimlerde (liste) ilk kaydın anahtarlarına bakıyoruz
        if isinstance(veri, list) and veri and isinstance(veri[0], dict):
            veri = veri[0]
        if isinstance(veri, dict):
            sozluk = veri
    except ValueError:
        # JSON değilse form biçimini dene: a=1&b=2
        sozluk = dict(parse_qsl(govde_metni))

    sonuc = {}
    for anahtar, deger in sozluk.items():
        anahtar = str(anahtar)
        ic = ic_json_ac(deger)
        if ic:
            for alt_anahtar, alt_deger in ic.items():
                sonuc[anahtar + "." + str(alt_anahtar)] = deger_kisalt(alt_deger)
        else:
            sonuc[anahtar] = deger_kisalt(deger)
    return sonuc


def istegi_cevir(url, tur, yontem, ip, referrer, govde_metni=None):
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
        "govde_parametreleri": govde_parametreleri_bul(govde_metni),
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


def bos_durum():
    """Henüz ölçülmeyen bir durum (reddet / kabul_et) için boş kayıt."""
    return {
        "basarili": False,
        "cerezler": [],
        "istekler": [],
        "izin_istekleri": [],
        "tcf": None,
    }


def sonucu_json_yap(sonuc):
    """siteyi_ac sonucunu CLAUDE.md bölüm 5'teki JSON biçimine çevirir."""
    return {
        "url": sonuc["url"],
        "tarih": datetime.now().isoformat(timespec="seconds"),
        "durumlar": {
            "izin_yok": {
                "basarili": sonuc["basarili"],
                "cerezler": sonuc["cerezler"],
                "istekler": sonuc["istekler"],
                "izin_istekleri": [],
                "tcf": None,
            },
            # Faz 2'de doldurulacak
            "reddet": bos_durum(),
            "kabul_et": bos_durum(),
        },
        "pencere": {"bulundu": False, "reddet_ilk_ekranda": False, "ekran_goruntusu": None},
        "hata": sonuc["hata"],
    }


def json_kaydet(veri, klasor=SONUC_KLASORU):
    """JSON verisini klasöre '<alan adı>.json' adıyla yazar, dosya yolunu döndürür."""
    klasor = Path(klasor)
    # Klasör yoksa oluştur (data/sonuclar git'e eklenmediği için başka bilgisayarda olmayabilir)
    klasor.mkdir(parents=True, exist_ok=True)
    dosya = klasor / (alan_adi_bul(veri["url"]) + ".json")
    # ensure_ascii=False: Türkçe karakterler bozulmadan yazılsın
    with open(dosya, "w", encoding="utf-8") as f:
        json.dump(veri, f, ensure_ascii=False, indent=2)
    return dosya


def siteyi_tara(url, bekleme_sn=10, klasor=SONUC_KLASORU):
    """Siteyi açar, sonucu JSON'a çevirip dosyaya yazar. Dosya yolunu döndürür."""
    sonuc = siteyi_ac(url, bekleme_sn)
    veri = sonucu_json_yap(sonuc)
    return json_kaydet(veri, klasor)


if __name__ == "__main__":
    # Dosya doğrudan çalıştırılınca bir deneme yapar
    dosya = siteyi_tara("https://www.metu.edu.tr")
    print("JSON yazıldı:", dosya)
