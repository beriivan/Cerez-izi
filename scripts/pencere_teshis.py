# Teşhis: Reddet/Kabul butonu bulunamayan sitelerde çerez penceresi neden yakalanmıyor?
# Her siteyi bir kez açar, 15 sn bekler, hiçbir şeye tıklamaz. Sonucu yazı olarak verir.
# Kullanım:  python scripts/pencere_teshis.py
import random
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

KOK_KLASOR = Path(__file__).resolve().parent.parent
CIKTI = KOK_KLASOR / "data" / "sonuclar" / "teshis.txt"

SITELER = [
    "https://www.sabah.com.tr", "https://www.sozcu.com.tr", "https://www.ntv.com.tr",
    "https://www.trendyol.com", "https://www.hepsiburada.com", "https://www.n11.com",
    "https://www.sahibinden.com", "https://www.ciceksepeti.com", "https://www.ziraatbank.com.tr",
    "https://www.isbank.com.tr", "https://www.turkiye.gov.tr", "https://www.gib.gov.tr",
    "https://www.meb.gov.tr", "https://www.saglik.gov.tr", "https://www.metu.edu.tr",
    "https://bogazici.edu.tr", "https://www.itu.edu.tr", "https://www.hacettepe.edu.tr",
]

IPUCU_KELIMELERI = ["cerez", "cookie", "kabul", "reddet", "onay", "tercih", "kvkk", "gizlilik", "ayar", "izin"]

# Sayfadaki (ve iframe'lerdeki) kısa metinli öğeleri toplar; hiçbir şeye tıklamaz
JS_ADAYLAR = """
() => {
  const sonuc = [];
  const ogeler = document.querySelectorAll('button, a, [role=button], input[type=button], input[type=submit], div, span');
  for (const o of ogeler) {
    const metin = ((o.innerText || o.value || '') + '').trim().replace(/\\s+/g, ' ');
    if (!metin || metin.length > 60) continue;
    const r = o.getBoundingClientRect();
    if (r.width === 0 || r.height === 0) continue;
    sonuc.push(o.tagName.toLowerCase() + ': ' + metin);
  }
  return sonuc;
}
"""

# Bilinen çerez yönetim sistemlerinin izleri
JS_CMP = """
() => {
  const izler = [];
  if (typeof window.__tcfapi === 'function') izler.push('tcfapi');
  if (document.getElementById('onetrust-banner-sdk')) izler.push('onetrust');
  if (document.getElementById('CybotCookiebotDialog')) izler.push('cookiebot');
  if (document.getElementById('didomi-host')) izler.push('didomi');
  if (document.querySelector('[class*=cookie i], [id*=cookie i], [class*=consent i], [id*=consent i]')) izler.push('cookie/consent adlı öğe');
  return izler;
}
"""


def metni_sadelestir(metin):
    """Karşılaştırma için: küçük harf, Türkçe harfler İngilizce karşılığına."""
    metin = metin.replace("İ", "i").replace("I", "i").replace("ı", "i")
    metin = metin.lower()
    for eski, yeni in zip("çğöşü", "cgosu"):
        metin = metin.replace(eski, yeni)
    return metin


def cerez_ipucu_mu(metin):
    """Metin çerezle ilgili bir kelime içeriyorsa True döner."""
    sade = metni_sadelestir(metin)
    return any(k in sade for k in IPUCU_KELIMELERI)


def siteyi_incele(url, bekleme_sn=15):
    """Siteyi bir kez açar, çerezle ilgili öğeleri ve yönetim sistemi izlerini listeler."""
    bilgi = {"url": url, "adaylar": [], "cmp": [], "iframe_sayisi": 0, "hata": None}
    try:
        with sync_playwright() as p:
            tarayici = p.chromium.launch(headless=True)
            sayfa = tarayici.new_context().new_page()
            sayfa.goto(url, timeout=45000, wait_until="domcontentloaded")
            sayfa.wait_for_timeout(bekleme_sn * 1000)
            bilgi["iframe_sayisi"] = len(sayfa.frames) - 1
            for cerceve in sayfa.frames:
                try:
                    for m in cerceve.evaluate(JS_ADAYLAR):
                        if cerez_ipucu_mu(m) and m not in bilgi["adaylar"]:
                            bilgi["adaylar"].append(m)
                    for iz in cerceve.evaluate(JS_CMP):
                        if iz not in bilgi["cmp"]:
                            bilgi["cmp"].append(iz)
                except Exception:
                    pass
            tarayici.close()
    except Exception as e:
        bilgi["hata"] = str(e)[:100].replace("\n", " ")
    return bilgi


def bilgiyi_yaz(bilgi):
    """Bir sitenin bilgisini birkaç satırlık yazıya çevirir."""
    satirlar = ["== " + bilgi["url"]]
    if bilgi["hata"]:
        satirlar.append("  HATA: " + bilgi["hata"])
        return "\n".join(satirlar)
    satirlar.append("  iframe: %d | cmp izi: %s" % (bilgi["iframe_sayisi"], ", ".join(bilgi["cmp"]) or "yok"))
    if bilgi["adaylar"]:
        for m in bilgi["adaylar"][:12]:
            satirlar.append("  - " + m)
    else:
        satirlar.append("  çerezle ilgili görünür öğe yok")
    return "\n".join(satirlar)


def main():
    CIKTI.parent.mkdir(parents=True, exist_ok=True)
    parcalar = []
    for sira, url in enumerate(SITELER, start=1):
        print("[%d/%d] %s" % (sira, len(SITELER), url), file=sys.stderr)
        parcalar.append(bilgiyi_yaz(siteyi_incele(url)))
        # Etik kural: siteler arası 5-10 sn bekleme
        time.sleep(random.uniform(5, 10))
    rapor = "\n".join(parcalar)
    CIKTI.write_text(rapor, encoding="utf-8")
    print(rapor)
    print("\nRapor dosyası:", CIKTI)


if __name__ == "__main__":
    main()
