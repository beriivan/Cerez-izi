# Çerez İzi - Bilgi türleri
# Görevi: bir isteğin parametrelerine bakıp hangi bilgilerin gönderildiğini bulmak.

# Her bilgi türü için, o türe işaret eden parametre adları.
# Adlar küçük harfle yazılı, karşılaştırırken de küçük harfe çevireceğiz.
from cerez_izi.analiz.takipci import takipci_bul, sitenin_kendisi
BILGI_TURLERI = {
    "sayfa":["dl","url","u","page","href","location","page_url"],
    "referrer": ["dr", "ref", "referrer", "referer"],
    "kimlik": ["uid", "cid", "user_id", "client_id", "_ga", "fbp", "gclid", "fbclid", "anonymous_id"],
    "cihaz": ["sr", "vp", "ul", "ua", "screen", "lang", "platform", "device"],
    "konum": ["lat", "lon", "lng", "geo", "city"],
    "kisisel": ["em", "email", "ph", "phone"],
}

BILGI_ADLARI={
    "sayfa": "Ziyaret ettiğiniz sayfa",
    "referrer": "Nereden geldiğiniz",
    "kimlik": "Sizi tanıyan kimlik numarası",
    "cihaz": "Cihaz ve tarayıcı bilgisi",
    "konum": "Konum",
    "kisisel": "E-posta / telefon (şifrelenmiş)",
}

def anahtar_turu_bul(anahtar):
    anahtar=anahtar.lower()
    # Her bilgi türünü ve ona ait parametre listesini geziyoruz.
    for tur , anahtarlar in BILGI_TURLERI.items():
        if anahtar in anahtarlar:
            return tur
    return None

def istek_bilgi_turleri(istek):
    # Bulduğumuz bilgi türlerini bir "küme" içinde topluyoruz.
    # Küme (set) aynı şeyi iki kere tutmaz.
    turler = set()

    # İki yerde parametre olabilir: adres satırında ve POST gövdesinde. İkisine de bakıyoruz.
    # .get(..., {}) anahtar yoksa hata vermek yerine boş sözlük verir.
    for parametreler in (istek.get("parametreler", {}), istek.get("govde_parametreleri", {})):
        # Sözlükte dönerken sadece parametre adlarına (anahtarlara) bakıyoruz.
        for anahtar in parametreler:
            # Parametre adının hangi bilgi türüne ait olduğunu soruyoruz.
            tur = anahtar_turu_bul(anahtar)
            # Bir türe uyduysa (None değilse) kümeye ekliyoruz.
            if tur is not None:
                turler.add(tur)

    return turler

def durum_bilgi_sirketleri(istekler, site_alan_adi, liste):
    # Sonuç: her bilgi türü için, o bilgiyi alan şirketlerin kümesi.
    sonuc = {}

    for istek in istekler:
        alan_adi = istek["alan_adi"]

        # Sitenin kendi alan adına giden istek takipçi sayılmaz, atla.
        if sitenin_kendisi(alan_adi, site_alan_adi):
            continue

        # İsteğin gittiği şirketi buluyoruz; bilinmiyorsa alan adını kullanıyoruz.
        sirket = takipci_bul(alan_adi, liste)["sirket"]
        if sirket == "Bilinmiyor":
            sirket = alan_adi

        # Bu istek hangi bilgi türlerini taşıyor? Her tür için şirketi o türün kümesine ekliyoruz.
        for tur in istek_bilgi_turleri(istek):
            if tur not in sonuc:
                sonuc[tur] = set()
            sonuc[tur].add(sirket)

    return sonuc

def sirket_bilgi_sayilari(istekler, site_alan_adi, liste):
    # Sonuç: her şirket için hangi bilgi türü kaç istekte gönderildi?
    # Örnek: {"Google": {"sayfa": 4, "kimlik": 6}}
    sonuc = {}

    for istek in istekler:
        alan_adi = istek["alan_adi"]
        if sitenin_kendisi(alan_adi, site_alan_adi):
            continue

        # Şirket adını sirket_tablosu ile aynı kuralla buluyoruz ki ekrandaki adla eşleşsin.
        sirket = takipci_bul(alan_adi, liste)["sirket"]
        if not sirket or sirket == "Bilinmiyor":
            sirket = alan_adi

        sayilar = sonuc.setdefault(sirket, {})  # şirket ilk kez görülüyorsa boş sözlük açar
        for tur in istek_bilgi_turleri(istek):
            sayilar[tur] = sayilar.get(tur, 0) + 1

    return sonuc


# Tarayıcı izinlerinin sade Türkçe adları (ölçümde İngilizce adlarla geliyor).
IZIN_ADLARI = {
    "geolocation": "Konumunuz",
    "notifications": "Bildirim gönderme",
    "camera": "Kameranız",
    "microphone": "Mikrofonunuz",
}


def izin_adlari_bul(izinler):
    # Her izni sade adına çeviriyoruz; sözlükte olmayan izin kendi adıyla kalır.
    adlar = []
    for izin in izinler:
        adlar.append(IZIN_ADLARI.get(izin, izin))
    return adlar


