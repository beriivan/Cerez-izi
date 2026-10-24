# Sitelerin tarayıcı izni (konum, bildirim, kamera, mikrofon) isteyip istemediğini kaydeder.
# Hiçbir izin verilmez; sadece "site şunu istedi" diye not alınır.

# Her sayfaya, sayfanın kendi kodlarından ÖNCE yerleştirilen izleyici kod.
# Site izin fonksiyonlarını çağırınca adı window.__cerezIziIzinler listesine yazılır,
# sonra çağrı olduğu gibi devam ettirilir.
IZIN_JS = """
(() => {
  const kayit = (window.__cerezIziIzinler = window.__cerezIziIzinler || []);
  const ekle = (ad) => { if (!kayit.includes(ad)) kayit.push(ad); };

  try {
    if (window.Notification && Notification.requestPermission) {
      const asil = Notification.requestPermission.bind(Notification);
      Notification.requestPermission = function (...a) { ekle('notifications'); return asil(...a); };
    }
  } catch (e) {}

  try {
    if (navigator.geolocation) {
      for (const ad of ['getCurrentPosition', 'watchPosition']) {
        const asil = navigator.geolocation[ad].bind(navigator.geolocation);
        navigator.geolocation[ad] = function (...a) { ekle('geolocation'); return asil(...a); };
      }
    }
  } catch (e) {}

  try {
    if (navigator.mediaDevices && navigator.mediaDevices.getUserMedia) {
      const asil = navigator.mediaDevices.getUserMedia.bind(navigator.mediaDevices);
      navigator.mediaDevices.getUserMedia = function (k) {
        if (k && k.video) ekle('camera');
        if (k && k.audio) ekle('microphone');
        return asil(k);
      };
    }
  } catch (e) {}
})();
"""


def izin_yakalayici_ekle(baglam):
    """İzleyici kodu oturuma ekler. Sayfa açılmadan ÖNCE çağrılmalı."""
    baglam.add_init_script(IZIN_JS)


def izinleri_oku(sayfa):
    """Sayfada ve içindeki çerçevelerde istenen izinleri okur, sıralı liste döndürür."""
    izinler = []
    for cerceve in sayfa.frames:
        try:
            liste = cerceve.evaluate("window.__cerezIziIzinler || []")
        except Exception:
            # Çerçeve kapanmış ya da erişilemiyorsa diğerlerine bakmaya devam et
            continue
        for ad in liste:
            if ad not in izinler:
                izinler.append(ad)
    return sorted(izinler)
