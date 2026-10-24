# Sitenin IAB TCF (şeffaflık ve izin çerçevesi) izin kaydını okur.
# Site TCF kullanıyorsa sayfada __tcfapi fonksiyonu bulunur; ona "izin kaydını ver" deriz.
# TCF kullanmayan sitelerde sonuç None (JSON'da null) olur.

# Tarayıcıda çalışan küçük kod: __tcfapi varsa getTCData ile izin kaydını alır.
# Cevap en fazla 3 saniye beklenir, gelmezse "yok" sayılır.
TCF_JS = """
() => new Promise((tamam) => {
  if (typeof window.__tcfapi !== 'function') { tamam(null); return; }
  const zamanAsimi = setTimeout(() => tamam(null), 3000);
  try {
    window.__tcfapi('getTCData', 2, (veri, basarili) => {
      clearTimeout(zamanAsimi);
      if (!basarili || !veri) { tamam(null); return; }
      const sayiListesi = (nesne) => Object.keys(nesne || {})
        .filter((k) => nesne[k]).map((k) => parseInt(k, 10))
        .filter((n) => !isNaN(n)).sort((a, b) => a - b);
      tamam({
        amaclar: sayiListesi(veri.purpose && veri.purpose.consents),
        ozel_ozellikler: sayiListesi(veri.specialFeatureOptins),
        sirket_sayisi: sayiListesi(veri.vendor && veri.vendor.consents).length,
      });
    });
  } catch (e) { clearTimeout(zamanAsimi); tamam(null); }
})
"""


def tcf_sonucunu_cevir(ham):
    """Tarayıcıdan gelen ham cevabı CLAUDE.md bölüm 5'teki 'tcf' biçimine çevirir."""
    if not ham:
        return None
    return {
        "var": True,
        "amaclar": list(ham.get("amaclar", [])),
        "ozel_ozellikler": list(ham.get("ozel_ozellikler", [])),
        "sirket_sayisi": int(ham.get("sirket_sayisi", 0)),
    }


def tcf_oku(sayfa):
    """Sayfadaki ve çerçevelerindeki TCF izin kaydını okur. Bulamazsa None döndürür."""
    for cerceve in sayfa.frames:
        try:
            ham = cerceve.evaluate(TCF_JS)
        except Exception:
            # Çerçeve kapanmış ya da erişilemiyorsa diğerlerine bakmaya devam et
            continue
        sonuc = tcf_sonucunu_cevir(ham)
        if sonuc:
            return sonuc
    return None
