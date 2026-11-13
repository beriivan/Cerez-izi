# Çerez penceresinin türünü belirler: secenekli / bilgilendirme / yok / bulunamadi


# Sayfada "çerez/cookie" geçen, cümle uzunluğunda bir bilgilendirme kutusu var mı?
# Altbilgi/menü/bağlantı içindeki kısa "Çerez Politikası" yazıları sayılmaz.
# Kutu ekrana yapışık (fixed/sticky) olmalı ya da id/class'ında cookie/consent/cerez geçmeli.
JS_BILGILENDIRME = """
() => {
  const kucuk = s => s.toLocaleLowerCase('tr');
  const geciyor = e => /çerez|cookie/.test(kucuk(e.innerText || ''));
  const adli = e => /cookie|consent|cerez|çerez/i.test((e.id || '') + ' ' + (e.className && e.className.toString ? e.className.toString() : ''));
  for (const e of document.querySelectorAll('body *')) {
    if (!geciyor(e)) continue;
    const metin = (e.innerText || '').trim();
    if (metin.length < 40 || metin.length > 500) continue;
    const r = e.getBoundingClientRect();
    if (r.width === 0 || r.height === 0) continue;
    if (e.closest('footer, nav, a')) continue;
    for (let k = e; k && k !== document.body; k = k.parentElement) {
      const konum = getComputedStyle(k).position;
      if (konum === 'fixed' || konum === 'sticky' || adli(k)) return true;
    }
  }
  return false;
}
"""
import time

def bilgilendirme_var_mi(sayfa):
    """Sayfada (iframe'ler dahil) çerezle ilgili bir bilgilendirme kutusu görünüyor mu?"""
    for cerceve in sayfa.frames:
        try:
            if cerceve.evaluate(JS_BILGILENDIRME):
                return True
        except Exception:
            # Kapanmış ya da erişilemeyen iframe'i atla
            pass
    return False


def bilgilendirme_bekleyerek_ara(sayfa, en_fazla_sn=15, aralik_sn=1):
    """Bilgilendirme kutusu geç gelebilir: bulunana kadar her aralik_sn saniyede bir dener."""
    bitis = time.time() + en_fazla_sn
    while True:
        if bilgilendirme_var_mi(sayfa):
            return True
        if time.time() >= bitis:
            return False
        sayfa.wait_for_timeout(aralik_sn * 1000)


def pencere_turu_bul(sayfa_acildi, reddet_bulundu, kabul_bulundu, bilgilendirme_var):
    """Ölçüm sonucundan pencere türünü çıkarır.

    bulunamadi: sayfa açılmadı, ölçüm yapılamadı
    secenekli: Reddet butonu var
    bilgilendirme: pencere/bant var ama Reddet yok (sadece Kabul/Okudum ya da sadece bilgi)
    yok: çerezle ilgili hiçbir pencere görünmüyor
    """
    if not sayfa_acildi:
        return "bulunamadi"
    if reddet_bulundu:
        return "secenekli"
    if kabul_bulundu or bilgilendirme_var:
        return "bilgilendirme"
    return "yok"
