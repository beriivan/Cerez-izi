# Teşhis 2: "çerez" yazan yerin çevresindeki tam metni ve tıklanabilir öğeleri gösterir.
# Hiçbir şeye tıklamaz. Kullanım:  python scripts/pencere_teshis2.py
import random
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

KOK_KLASOR = Path(__file__).resolve().parent.parent
CIKTI = KOK_KLASOR / "data" / "sonuclar" / "teshis2.txt"

SITELER = [
    "https://www.sabah.com.tr",
    "https://www.sozcu.com.tr",
    "https://www.ntv.com.tr",
    "https://www.saglik.gov.tr",
]

# "çerez/cookie" geçen en küçük öğeleri bulur, yukarı doğru tıklanabilir öğe içeren kutuya çıkar
JS_KUTULAR = """
() => {
  const kucuk = s => s.toLocaleLowerCase('tr');
  const geciyor = e => /çerez|cookie/.test(kucuk(e.innerText || ''));
  const tum = Array.from(document.querySelectorAll('body *'));
  const yapraklar = tum.filter(e => geciyor(e) && !Array.from(e.children).some(geciyor));
  const sonuc = [];
  const gorulen = new Set();
  for (const yaprak of yapraklar) {
    let kutu = yaprak;
    for (let i = 0; i < 5 && kutu.parentElement; i++) {
      if (kutu.querySelector('button, [role=button], input[type=button], input[type=submit]')) break;
      kutu = kutu.parentElement;
    }
    if (gorulen.has(kutu)) continue;
    gorulen.add(kutu);
    const r = kutu.getBoundingClientRect();
    const tiklanabilir = Array.from(kutu.querySelectorAll('button, a, [role=button], input[type=button], input[type=submit], div, span'))
      .map(x => ((x.innerText || x.value || '') + '').trim().replace(/\\s+/g, ' '))
      .filter(t => t && t.length <= 30);
    sonuc.push({
      etiket: kutu.tagName.toLowerCase(),
      kimlik: ((kutu.id || '') + ' ' + (kutu.className && kutu.className.toString ? kutu.className.toString() : '')).slice(0, 80),
      gorunur: r.width > 0 && r.height > 0,
      metin: (kutu.innerText || '').trim().replace(/\\s+/g, ' ').slice(0, 250),
      kisa_metinler: Array.from(new Set(tiklanabilir)).slice(0, 10),
    });
  }
  return sonuc;
}
"""


def kutuyu_yaz(kutu):
    """Bir kutunun bilgisini okunur birkaç satıra çevirir."""
    return "\n".join([
        "  [%s] %s | görünür: %s" % (kutu["etiket"], kutu["kimlik"].strip(), kutu["gorunur"]),
        "    metin: " + kutu["metin"],
        "    kısa metinler: " + " / ".join(kutu["kisa_metinler"]),
    ])


def siteyi_incele(url, bekleme_sn=15):
    """Siteyi bir kez açar, çerez geçen kutuları toplar. (kutular, hata) döndürür."""
    kutular = []
    hata = None
    try:
        with sync_playwright() as p:
            tarayici = p.chromium.launch(headless=True)
            sayfa = tarayici.new_context().new_page()
            sayfa.goto(url, timeout=45000, wait_until="domcontentloaded")
            sayfa.wait_for_timeout(bekleme_sn * 1000)
            for cerceve in sayfa.frames:
                try:
                    for k in cerceve.evaluate(JS_KUTULAR):
                        k["cerceve"] = cerceve.url[:60]
                        kutular.append(k)
                except Exception:
                    pass
            tarayici.close()
    except Exception as e:
        hata = str(e)[:100].replace("\n", " ")
    return kutular, hata


def main():
    CIKTI.parent.mkdir(parents=True, exist_ok=True)
    parcalar = []
    for sira, url in enumerate(SITELER, start=1):
        print("[%d/%d] %s" % (sira, len(SITELER), url), file=sys.stderr)
        kutular, hata = siteyi_incele(url)
        parcalar.append("== " + url)
        if hata:
            parcalar.append("  HATA: " + hata)
        for k in kutular[:6]:
            parcalar.append("  çerçeve: " + k["cerceve"])
            parcalar.append(kutuyu_yaz(k))
        time.sleep(random.uniform(5, 10))
    rapor = "\n".join(parcalar)
    CIKTI.write_text(rapor, encoding="utf-8")
    print(rapor)
    print("\nRapor dosyası:", CIKTI)


if __name__ == "__main__":
    main()
