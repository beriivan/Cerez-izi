# Çerez penceresindeki "Reddet" ve "Kabul et" butonlarını bulur.

# Aranacak kelimeler (CLAUDE.md bölüm 7)
REDDET_KELIMELERI = [
    "Reddet", "Tümünü reddet", "Hepsini reddet", "Kabul etmiyorum", "Reddediyorum",
    "Sadece zorunlu", "Yalnızca gerekli", "Reject all", "Decline", "Only necessary",
]
KABUL_KELIMELERI = [
    "Kabul et", "Tümünü kabul et", "Hepsini kabul et", "Kabul ediyorum", "Onayla", "Anladım",
    "Accept all", "Accept", "I agree",
]


def karsilastirma_metni(metin):
    """Metni karşılaştırmaya hazırlar: küçük harf, tek boşluk, İ/I/ı hepsi 'i'."""
    # Python'da "İ".lower() bozuk sonuç verir, o yüzden önce biz değiştiriyoruz
    metin = metin.replace("İ", "i").replace("I", "i").replace("ı", "i")
    metin = metin.lower()
    # Baştaki/sondaki boşlukları at, aradaki fazla boşlukları teke indir
    return " ".join(metin.split())


def eslesme_bul(buton_metinleri, kelimeler, yasak_kelimeler=()):
    """Buton yazıları arasında kelime listesine uyan ilkinin sırasını döndürür.

    Bulamazsa None döner. yasak_kelimeler: bu kelimeleri içeren butonlar atlanır
    (kabul ararken 'Kabul etmiyorum' butonuna yanlışlıkla tıklamamak için).
    """
    metinler = [karsilastirma_metni(m) for m in buton_metinleri]
    kelimeler = [karsilastirma_metni(k) for k in kelimeler]
    yasaklar = [karsilastirma_metni(y) for y in yasak_kelimeler]

    # 1. tur: buton yazısı kelimeyle tıpatıp aynı mı?
    for sira, metin in enumerate(metinler):
        if metin in kelimeler:
            return sira

    # 2. tur: buton yazısı kelimeyi içeriyor mu? ('Accept all cookies' gibi)
    for sira, metin in enumerate(metinler):
        if any(y in metin for y in yasaklar):
            continue
        if any(k in metin for k in kelimeler):
            return sira

    return None 


# Sayfada buton gibi davranan elemanları seçen CSS seçici
BUTON_SECICI = "button, a, [role=button], input[type=button], input[type=submit], div, span, li"

# Tarayıcıda çalışan küçük kod: elemanların yazısını verir, görünmeyenler için boş yazı verir
JS_METINLER = """
elemanlar => elemanlar.map(e => {
    const gorunur = e.getClientRects().length > 0;
    const metin = (e.innerText || e.value || e.getAttribute('aria-label') || '').trim();
    return gorunur ? metin : '';
})
"""


def buton_tikla(sayfa, kelimeler, yasak_kelimeler=()):
    """Sayfadaki butonlar arasında kelimelere uyanı bulup tıklar. Tıkladıysa True döner."""
    # sayfa.frames: ana sayfa + içindeki tüm çerçeveler (çerez penceresi sık sık çerçevede olur)
    for cerceve in sayfa.frames:
        try:
            metinler = cerceve.eval_on_selector_all(BUTON_SECICI, JS_METINLER)
            # Çok uzun yazılar buton değil paragraf/bağlantıdır, onları atlıyoruz
            metinler = [m if len(m) <= 40 else "" for m in metinler]
            sira = eslesme_bul(metinler, kelimeler, yasak_kelimeler)
            if sira is None:
                continue
            cerceve.locator(BUTON_SECICI).nth(sira).click(timeout=3000)
            return True
        except Exception:
            # Bu çerçevede sorun çıktıysa diğerlerine bakmaya devam et
            continue
    return False


import time


def buton_tikla_bekleyerek(sayfa, kelimeler, yasak_kelimeler=(), en_fazla_sn=15, aralik_sn=1):
    """Çerez penceresi geç gelebilir: buton bulunana kadar her aralik_sn saniyede bir dener.

    Tıkladıysa True döner. en_fazla_sn dolunca bulamadıysa False döner.
    """
    bitis = time.time() + en_fazla_sn
    while True:
        if buton_tikla(sayfa, kelimeler, yasak_kelimeler):
            return True
        if time.time() >= bitis:
            return False
        sayfa.wait_for_timeout(aralik_sn * 1000)
