# Çerez İzi - Bilgi türleri
# Görevi: bir isteğin parametrelerine bakıp hangi bilgilerin gönderildiğini bulmak.

# Her bilgi türü için, o türe işaret eden parametre adları.
# Adlar küçük harfle yazılı, karşılaştırırken de küçük harfe çevireceğiz.

BILGI_TURLERI = {
    "sayfa":["dl","url","u","page","href","location","page_url"],
    "referrer": ["dr", "ref", "referrer", "referer"],
    "kimlik": ["uid", "cid", "user_id", "client_id", "_ga", "fbp", "gclid", "fbclid", "anonymous_id"],
    "cihaz": ["sr", "vp", "ul", "ua", "screen", "lang", "platform", "device"],
    "konum": ["lat", "lon", "lng", "geo", "city"],
    "kisisel": ["em", "email", "ph", "phone"],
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
