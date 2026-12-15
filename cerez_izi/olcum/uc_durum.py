# Üç durumlu ölçüm: izin yok / reddet / kabul et.
# Her durum ayrı, temiz bir tarayıcı oturumunda ölçülür.
import time
from datetime import datetime

from playwright.sync_api import sync_playwright

from buton_bulucu import KABUL_KELIMELERI, REDDET_KELIMELERI, buton_tikla_bekleyerek
from izin_yakalayici import izin_yakalayici_ekle, izinleri_oku
from tcf_okuyucu import tcf_oku
from tarayici import SONUC_KLASORU, cerezleri_oku, istegi_cevir, json_kaydet
from pencere_turu import bilgilendirme_bekleyerek_ara, pencere_turu_bul

DURUMLAR = ["izin_yok", "reddet", "kabul_et"]


def durumu_olc(url, durum, bekleme_sn=10, tikla_oncesi_bekleme_sn=5, buton_bekleme_sn=15):
    """Siteyi temiz bir oturumda açar, gerekirse butona tıklar, çerez ve istekleri toplar.

    durum: "izin_yok" (tıklama yok), "reddet" veya "kabul_et".
    (durum_sonucu, hata) döndürür; durum_sonucu CLAUDE.md bölüm 5'teki biçimdedir.
    """
    sonuc = {
        "basarili": False,
        "cerezler": [],
        "istekler": [],
        "izin_istekleri": [],
        "tcf": None,
    }
    # Reddet/kabul durumlarında buton bulunamazsa bu değer kalır
    if durum != "izin_yok":
        sonuc["buton_yontemi"] = "bulunamadi"

    istekler = []
    hata = None

    def yanit_geldi(yanit):
        """Playwright her yanıtta bu fonksiyonu kendisi çağırır."""
        try:
            istek = yanit.request
            # data: gibi internete çıkmayan adresleri atlıyoruz
            if not istek.url.startswith("http"):
                return
            adres = yanit.server_addr()
            ip = adres["ipAddress"] if adres else None
            referrer = istek.headers.get("referer")
                        # POST gövdesi (varsa); okunamayan isteklerde None kalır
            try:
                govde = istek.post_data
            except Exception:
                govde = None
            istekler.append(istegi_cevir(istek.url, istek.resource_type, istek.method, ip, referrer, govde))
        except Exception:
            # Tek bir istekte sorun çıkarsa tüm ölçümü bozmasın
            pass

    try:
        with sync_playwright() as p:
            tarayici = p.chromium.launch(
            headless=True,
            args=["--disable-blink-features=AutomationControlled"],
)
            # Her durum için yeni context: çerezler boş başlar, durumlar birbirine karışmaz
            baglam = tarayici.new_context(
              locale="tr-TR",
              timezone_id="Europe/Istanbul",
              viewport={"width": 1366, "height": 768},
              user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    ),
)
            izin_yakalayici_ekle(baglam)
            sayfa = baglam.new_page()
            sayfa.on("response", yanit_geldi)

            sayfa.goto(url, timeout=45000, wait_until="domcontentloaded")
            # Çerez penceresinin ekrana gelmesi için bekle
            sayfa.wait_for_timeout(tikla_oncesi_bekleme_sn * 1000)
            if durum == "izin_yok":
                                sonuc["bilgilendirme_var"] = bilgilendirme_bekleyerek_ara(sayfa, en_fazla_sn=buton_bekleme_sn)

            tiklandi = True
            if durum == "reddet":
                tiklandi = buton_tikla_bekleyerek(sayfa, REDDET_KELIMELERI, en_fazla_sn=buton_bekleme_sn)
            elif durum == "kabul_et":
                tiklandi = buton_tikla_bekleyerek(sayfa, KABUL_KELIMELERI, REDDET_KELIMELERI, en_fazla_sn=buton_bekleme_sn)
            # Buton bulunamadıysa bu durum ölçülmemiş sayılır, veri boş kalır
            if tiklandi:
                if durum != "izin_yok":
                    sonuc["buton_yontemi"] = "metin"
                # Tıklamadan sonra takipçi isteklerinin gelmesi için bekle
                sayfa.wait_for_timeout(bekleme_sn * 1000)
                sonuc["cerezler"] = cerezleri_oku(baglam, url)
                sonuc["izin_istekleri"] = izinleri_oku(sayfa)
                sonuc["tcf"] = tcf_oku(sayfa)
                sonuc["istekler"] = istekler
                sonuc["basarili"] = True
            tarayici.close()
    except Exception as e:
        hata = str(e)

    return sonuc, hata


def uc_durumlu_json_yap(url, durumlar, hata, bilgilendirme_var=False):
    """Üç durumun sonucunu CLAUDE.md bölüm 5'teki JSON biçimine koyar."""
    reddet_bulundu = durumlar["reddet"]["basarili"]
    kabul_bulundu = durumlar["kabul_et"]["basarili"]
    return {
        "url": url,
        "tarih": datetime.now().isoformat(timespec="seconds"),
        "durumlar": durumlar,
        "pencere": {
            "bulundu": reddet_bulundu or kabul_bulundu,
            # Şimdilik yaklaşık: Reddet butonu bulunduysa ilk ekranda sayıyoruz
            "reddet_ilk_ekranda": reddet_bulundu,
            "ekran_goruntusu": None,
            "pencere_turu": pencere_turu_bul(
                durumlar["izin_yok"]["basarili"], reddet_bulundu, kabul_bulundu, bilgilendirme_var
            ),
        },
        "hata": hata,
    }


def siteyi_uc_durumda_tara(url, bekleme_sn=10, klasor=SONUC_KLASORU, durumlar_arasi_bekleme_sn=5):
    """Siteyi üç durumda sırayla ölçer, sonucu JSON'a yazar, dosya yolunu döndürür."""
    durumlar = {}
    hata = None
    for sira, durum in enumerate(DURUMLAR):
        # Aynı siteye arka arkaya istek atmamak için durumlar arasında bekle
        if sira > 0:
            time.sleep(durumlar_arasi_bekleme_sn)
        durum_sonucu, durum_hatasi = durumu_olc(url, durum, bekleme_sn)
        durumlar[durum] = durum_sonucu
        hata = hata or durum_hatasi
    bilgilendirme_var = durumlar["izin_yok"].pop("bilgilendirme_var", False)
    veri = uc_durumlu_json_yap(url, durumlar, hata, bilgilendirme_var)
    return json_kaydet(veri, klasor)


