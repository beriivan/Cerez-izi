# Çerez İzi — Proje Tanımı (Claude Code için)

> Bu dosyayı repo kök dizinine `CLAUDE.md` adıyla koyun. Claude Code her oturumda bu dosyayı otomatik okur.

## 1. Proje özeti

**Çerez İzi**, bir web sitesine girildiğinde ve çerezler kabul/reddedildiğinde kullanıcının verilerinin hangi şirketlere ve ülkelere gittiğini **ölçen** ve sonucu **sade Türkçe** ile gösteren bir gizlilik analiz aracıdır.

Bilgisayar Mühendisliği 4. sınıf bitirme projesidir.

- **Ekip:** Satı (ölçüm motoru) ve Berivan (analiz + arayüz)
- **Teslim:** 20 Aralık 2026 (rapor + çalışan uygulama + sunum)
- **Özellik dondurma:** 22 Kasım 2026. Bu tarihten sonra yeni özellik eklenmez, yalnızca hata düzeltilir.

### Temel fikir

Her site **üç ayrı temiz tarayıcı oturumunda** açılır:

1. **İzin yok:** Hiçbir şeye tıklanmaz.
2. **Reddet:** Çerez penceresinde "Reddet" tıklanır.
3. **Kabul et:** Çerez penceresinde "Kabul et" tıklanır.

Her durumda çerezler ve ağ istekleri kaydedilir, takipçi listeleriyle şirketlere eşlenir. **"Reddet" sonrasında görülen takipçi = olası ihlal.**

Projenin **en önemli kısmı**, kullanıcıya yalnızca "kaç şirket" değil, **hangi izinleri verdiğini ve hangi bilgilerinin paylaşıldığını** göstermektir:

- **Beyan edilen (izin verilen):** Site IAB TCF standardını kullanıyorsa, "Kabul et" sonrası tarayıcıdaki izin kaydı `__tcfapi('getTCData')` ile okunur: hangi **amaçlara** (ör. kişiselleştirilmiş reklam, hassas konum) ve kaç **şirkete** izin verildiği.
- **Ölçülen (gerçekte gönderilen):** Takipçilere giden isteklerin içindeki bilgi türleri: ziyaret edilen sayfa, nereden gelindiği (referrer), benzersiz kimlik, cihaz bilgisi, konum, e-posta/telefon (genelde hash'li).
- **Tarayıcı izinleri:** Sitenin konum, bildirim, kamera, mikrofon izni isteyip istemediği.
- **Karşılaştırma:** "Reddet dediniz, ama 3 şirkete ziyaret ettiğiniz sayfa ve kimlik numaranız gönderildi."

**Sınır:** Araç yalnızca tarayıcıdan dışarı **gönderileni** görür; şirketin veriyle sunucuda ne yaptığını göremez. Arayüz ve raporda "gönderilen bilgiler" ifadesi kullanılır.

Bu yöntem literatürde kabul görmüştür (bkz. Tang vd., *Navigating Cookie Consent Violations Across the Globe*, USENIX Security 2025). Projenin katkısı, yöntemi **Türk sitelerine ve KVKK çerçevesine** uygulamaktır.

### Kullanıcı ne görür?

Streamlit web uygulaması:
- Site adresi yazılır → "Tara" → rapor: A–E gizlilik notu, üç durumun karşılaştırması, **"Neye izin verdiniz?"** (TCF amaçları ve şirket sayısı), **"Hangi bilgileriniz gönderildi?"** (bilgi türü × şirket), tarayıcı izinleri, veri alan şirketler, ülkeler, bulunan sorunlar, sade Türkçe özet.
- Türkiye paneli: 200–300 Türk sitesinin toplu tarama sonuçları, kategori bazında.

Kullanıcı hiçbir şey indirmez; uygulama tarayıcıda açılan bir web sayfasıdır.

---

## 2. Kapsam

### Teslimde olacak (zorunlu)
- Üç durumlu ölçüm (Playwright)
- Çerez penceresinde buton bulma (TCF → Consent-O-Matic kuralları → Türkçe/İngilizce metin arama)
- Takipçi eşleştirme (Tracker Radar, EasyPrivacy)
- **İzin ve paylaşılan bilgi analizi (projenin ana çıktısı):**
  - TCF izin kaydını okuma: izin verilen amaçlar, özel özellikler, şirket sayısı
  - İsteklerde gönderilen bilgi türlerini tespit etme (sayfa, referrer, kimlik, cihaz, konum, e-posta/telefon)
  - Tarayıcı izin isteklerini kaydetme (konum, bildirim, kamera, mikrofon)
  - Beyan edilen ile gerçekte gönderilenin karşılaştırması
- Ülke tespiti (GeoLite2)
- A–E gizlilik notu
- Streamlit: site raporu sayfası
- Streamlit: Türkiye araştırma paneli (200–300 site)
- Bilinmeyen takipçi sınıflandırma modeli (scikit-learn / LightGBM)

### Zaman kalırsa
- Parmak izi (fingerprinting) tespiti
- Kural tabanlı karanlık desen kontrolü (buton boyutu/rengi, "Reddet" ilk ekranda mı)
- İki siteyi karşılaştırma sayfası

### Kapsam DIŞI (yapılmayacak, raporda "gelecek çalışma")
- Chrome eklentisi, otomatik reddet
- Haftalık karne, canlı rozet, site sahibi modu
- KVKK şikâyet taslağı
- Görüntü tabanlı (YOLO vb.) karanlık desen modeli
- Docker, FastAPI, PostgreSQL

---

## 3. Teknolojiler

| Katman | Teknoloji | Ne için | Sorumlu |
|---|---|---|---|
| Dil | Python 3.12 | Projenin tek dili | İkisi |
| Ölçüm | Playwright (Chromium) | Siteyi temiz tarayıcıda açma, butona tıklama, çerez/istek kaydetme, ekran görüntüsü | Satı |
| Ölçüm | Consent-O-Matic kuralları | Çerez penceresi butonlarını bulma | Satı |
| Ölçüm | tldextract | Alan adı ayrıştırma (`px.reklam.com` → `reklam.com`) | Satı |
| Analiz | DuckDuckGo Tracker Radar, EasyPrivacy | Alan adı → şirket + kategori | Berivan |
| Analiz | GeoLite2 + geoip2 | IP → ülke | Berivan |
| Analiz | pandas | Sonuçları tabloya dökme, analiz | Berivan |
| Yapay zekâ | scikit-learn, LightGBM | Listelerde olmayan takipçileri sınıflandırma | İkisi |
| Arayüz | Streamlit | Web arayüzü | Berivan |
| Arayüz | Plotly | Grafikler | Berivan |
| Veri | SQLite (Python'un `sqlite3` modülü) | Tarama sonuçlarını saklama | Berivan |
| Çalışma | Git + GitHub, VS Code | Kod paylaşımı | İkisi |
| Test | pytest | Temel fonksiyon testleri | İkisi |

**Kurulum:**
```bash
pip install playwright streamlit plotly pandas tldextract geoip2 scikit-learn lightgbm pytest
playwright install chromium
```

---

## 4. Dosya yapısı

```
cerez-izi/
├── CLAUDE.md                  # bu dosya
├── README.md                  # kurulum ve çalıştırma
├── requirements.txt
├── app.py                     # Streamlit giriş sayfası (Berivan)
├── pages/
│   ├── 1_Site_Raporu.py       # tek site raporu (Berivan)
│   └── 2_Turkiye_Paneli.py    # toplu tarama sonuçları (Berivan)
├── cerez_izi/
│   ├── __init__.py
│   ├── olcum/                 # Satı
│   │   ├── tarayici.py        # 3 durumlu ölçüm
│   │   ├── buton_bulucu.py    # Reddet/Kabul et bulma
│   │   ├── tcf_okuyucu.py     # __tcfapi ile izin kaydını okuma
│   │   └── parmak_izi.py      # (opsiyonel)
│   ├── analiz/                # Berivan
│   │   ├── takipci.py         # alan adı → şirket/kategori
│   │   ├── bilgi_turleri.py   # istek parametreleri → bilgi türü
│   │   ├── ulke.py            # IP → ülke
│   │   └── puanlama.py        # A–E notu
│   ├── veri/
│   │   └── veritabani.py      # SQLite okuma/yazma (Berivan)
│   └── ml/                    # ikisi
│       ├── ozellikler.py
│       └── model.py
├── scripts/
│   └── toplu_tarama.py        # site listesini tarar (Satı)
├── data/
│   ├── siteler.csv            # url, kategori
│   ├── listeler/              # Tracker Radar, EasyPrivacy, GeoLite2 (git'e eklenmez)
│   └── sonuclar/              # JSON çıktıları, cerez_izi.db (git'e eklenmez)
└── tests/
    ├── test_bilgi_turleri.py
    ├── test_takipci.py
    ├── test_puanlama.py
    └── test_buton_bulucu.py
```

`.gitignore` içine: `data/listeler/`, `data/sonuclar/`, `__pycache__/`, `.venv/`.

---

## 5. Veri formatları

### Ölçüm çıktısı (`tarayici.py` → JSON)

Satı'nın modülü bunu üretir, Berivan'ın modülleri bunu okur. **Bu formatı değiştirmeden önce ikiniz anlaşın.**

```json
{
  "url": "https://ornek.com.tr",
  "tarih": "2026-11-10T14:30:00",
  "durumlar": {
    "izin_yok": {
      "basarili": true,
      "cerezler": [
        {"ad": "_ga", "alan_adi": ".ornek.com.tr", "ucuncu_taraf": false, "sure_gun": 730}
      ],
      "istekler": [
        {
          "url": "https://px.reklam.com/p?uid=a81f&dl=https%3A%2F%2Fornek.com.tr%2Fhaber",
          "alan_adi": "reklam.com",
          "ip": "1.2.3.4",
          "tur": "image",
          "yontem": "GET",
          "parametreler": {"uid": "a81f", "dl": "https://ornek.com.tr/haber"},
          "govde_parametreleri": {},
          "referrer": "https://ornek.com.tr/haber"
        }
      ],
      "izin_istekleri": ["notifications"],
      "tcf": null
    },
    "reddet": { "basarili": true, "buton_yontemi": "consent-o-matic", "cerezler": [], "istekler": [], "izin_istekleri": [], "tcf": {"var": true, "amaclar": [1], "ozel_ozellikler": [], "sirket_sayisi": 0} },
    "kabul_et": { "basarili": true, "buton_yontemi": "metin", "cerezler": [], "istekler": [], "izin_istekleri": [], "tcf": {"var": true, "amaclar": [1, 2, 3, 4, 7, 9, 10], "ozel_ozellikler": [1], "sirket_sayisi": 214} }
  },
  "pencere": {
    "bulundu": true,
    "reddet_ilk_ekranda": false,
    "ekran_goruntusu": "data/sonuclar/ornek.com.tr_pencere.png"
  },
  "hata": null
}
```

`buton_yontemi` değerleri: `"tcf"`, `"consent-o-matic"`, `"metin"`, `"bulunamadi"`.

`tcf`: Site TCF kullanmıyorsa `null`. `amaclar` ve `ozel_ozellikler` numaraları bölüm 7'deki listeye karşılık gelir. `govde_parametreleri`: POST isteklerinin gövdesindeki anahtar-değer çiftleri (JSON veya form ise).

**Gizlilik:** Parametre değerleri (kimlik numaraları vb.) yalnızca analiz için tutulur; arayüzde ve raporda değerler değil, yalnızca **bilgi türleri** gösterilir.

### SQLite tabloları
- `taramalar(id, url, kategori, tarih, not_harfi, basarili)`
- `takipciler(tarama_id, durum, alan_adi, sirket, kategori, ulke)`
- `paylasilan_bilgiler(tarama_id, durum, alan_adi, sirket, bilgi_turu, anahtar)`
- `tcf_izinleri(tarama_id, durum, tur, numara, ad)` — `tur`: "amac" veya "ozel_ozellik"
- `tarayici_izinleri(tarama_id, durum, izin)`
- `bulgular(tarama_id, tur, aciklama, ciddiyet)`

---

## 6. Fazlar

Her fazın sonunda **"Bitti sayılır"** maddeleri sağlanmadan sonraki faza geçilmez.

### Faz 0 — Kurulum ve öğrenme (19–25 Ekim)
- [ ] GitHub reposu, iki kişi de erişebiliyor
- [ ] Dosya yapısı (bölüm 4) oluşturuldu, boş dosyalar dahil
- [ ] `requirements.txt`, `.gitignore`, `README.md`
- [ ] Satı: Playwright ile bir siteyi açıp başlığını yazdıran script
- [ ] Berivan: bir CSV'yi tablo + grafik olarak gösteren Streamlit sayfası
- [ ] `data/siteler.csv`: 5 kategoriden (haber, e-ticaret, bankacılık, kamu, eğitim) 20'şer site

**Bitti sayılır:** İkisi de `streamlit run app.py` ve `playwright` scriptini kendi bilgisayarında çalıştırabiliyor.

### Faz 1 — Tek site uçtan uca (26 Ekim – 1 Kasım)
- [ ] Satı: `tarayici.py` — tek siteyi **izin yok** durumunda açar, 10 sn bekler, çerezleri ve istekleri bölüm 5'teki JSON'a yazar
- [ ] Berivan: `1_Site_Raporu.py` — JSON dosyasını okuyup çerez ve istek listesini tablo olarak gösterir

**Bitti sayılır:** Bir site adresi → JSON → ekranda tablo.

### Faz 2 — Üç durum ve takipçi eşleştirme (2–8 Kasım)
- [ ] Satı: `buton_bulucu.py` — sırayla: (1) `__tcfapi` var mı, (2) Consent-O-Matic kuralları, (3) metin arama
- [ ] Satı: `tarayici.py` üç durumu ayrı temiz oturumlarda çalıştırır
- [ ] Satı: isteklerin URL parametrelerini, POST gövdesini ve referrer'ı JSON'a kaydeder
- [ ] Satı: `tcf_okuyucu.py` — her durumda `__tcfapi('getTCData')` ile izin kaydını okur (yoksa `null`)
- [ ] Satı: tarayıcı izin isteklerini (konum, bildirim, kamera, mikrofon) yakalar
- [ ] Berivan: `takipci.py` — alan adını Tracker Radar ve EasyPrivacy ile şirket + kategoriye eşler
- [ ] Berivan: `veritabani.py` — sonuçları SQLite'a yazar
- [ ] Testler: `test_takipci.py`, `test_buton_bulucu.py`

**Bitti sayılır:** 5 sitede üç durumun karşılaştırması veritabanında.

### Faz 3 — Analiz, puanlama, rapor ekranı (9–15 Kasım)
- [ ] Berivan: `bilgi_turleri.py` — istek parametrelerini bölüm 7'deki listeyle bilgi türlerine çevirir
- [ ] Berivan: `ulke.py` (GeoLite2), `puanlama.py` (bölüm 7'deki kurallar)
- [ ] Berivan: rapor sayfası — not, üç durum kartları, **"Neye izin verdiniz?"** (TCF amaçları Türkçe adlarıyla + şirket sayısı), **"Hangi bilgileriniz gönderildi?"** (bilgi türü × durum tablosu, hangi şirketlere), tarayıcı izinleri, şirket tablosu, ülkeler, sorunlar, sade Türkçe özet
- [ ] Test: `test_bilgi_turleri.py`
- [ ] Satı: (opsiyonel) `parmak_izi.py`
- [ ] Satı: `toplu_tarama.py` ile **30 sitelik deneme taraması**

**Bitti sayılır (KONTROL NOKTASI 1):** 30 sitenin raporu ekranda görüntülenebiliyor.
**Tutmazsa:** Parmak izi kesilir.

### Faz 4 — Toplu tarama ve Türkiye paneli (16–22 Kasım)
- [ ] Satı: 200–300 site taranır (siteler arası 5–10 sn bekleme)
- [ ] Berivan: `2_Turkiye_Paneli.py` — özet kartlar (% ret sonrası takip, % izinsiz takip, % "Reddet" ilk ekranda değil, ortalama şirket sayısı), **en sık paylaşılan bilgi türleri** (ör. "% X sitede reddettikten sonra bile sayfa bilgisi gönderiliyor"), TCF kullanan sitelerde ortalama izin verilen şirket sayısı, kategori bazlı grafik, site tablosu

**Bitti sayılır (KONTROL NOKTASI 2 — ÖZELLİK DONDURMA, 22 Kasım):** Teslimdeki tüm zorunlu özellikler (ML hariç) çalışıyor.
**Tutmazsa:** Site sayısı 100'e iner, karanlık desen kontrolü kesilir.

### Faz 5 — Yapay zekâ (23–29 Kasım)
- [ ] `ozellikler.py`: her alan adı için özellikler — kaç farklı sitede görüldü, 1×1 piksel isteği var mı, URL'de uzun kimlik benzeri parametre, üçüncü taraf çerez yazıyor mu, istek sayısı
- [ ] Etiketler: listelerde takipçi olanlar = 1, bilinen CDN/font/görsel servisleri = 0
- [ ] `model.py`: lojistik regresyon (karşılaştırma) + LightGBM; precision, recall, F1
- [ ] (opsiyonel) Berivan: kural tabanlı karanlık desen kontrolü

**Bitti sayılır:** Model sonuç tablosu ve listelerde olmayan alan adları için tahminler.

### Faz 6 — Doğrulama ve test (30 Kasım – 6 Aralık)
- [ ] Satı: 30 site tarayıcının geliştirici araçlarıyla elle kontrol edilir, araçla karşılaştırılır
- [ ] Satı: aynı siteler farklı günde tekrar taranır (tutarlılık)
- [ ] Berivan: 10–15 kişiyle kullanıcı testi (açıklamaların anlaşılırlığı, 1–5)
- [ ] Hata düzeltme

**Bitti sayılır:** Sonuç tabloları ve grafikler rapora hazır.

### Faz 7 — Rapor ve teslim (7–20 Aralık)
- [ ] 13 Aralık: rapor taslağı danışmana (KONTROL NOKTASI 3)
- [ ] README: kurulum ve çalıştırma adımları
- [ ] Sunum ve demo provası
- [ ] 20 Aralık: TESLİM

---

## 7. Kurallar ve sabitler

### Buton arama kelimeleri
- **Reddet:** "Reddet", "Tümünü reddet", "Hepsini reddet", "Kabul etmiyorum", "Sadece zorunlu", "Yalnızca gerekli", "Reject all", "Decline", "Only necessary"
- **Kabul et:** "Kabul et", "Tümünü kabul et", "Hepsini kabul et", "Onayla", "Anladım", "Accept all", "Accept", "I agree"

Büyük/küçük harf ve Türkçe karakterler (İ/i, ı/I) dikkate alınmalı.

### TCF amaçları (IAB TCF v2.2) — arayüzde Türkçe adlarıyla
Numaraları ve adları IAB'nin güncel resmî listesinden doğrulayın.

| No | Amaç (Türkçe, sade) |
|---|---|
| 1 | Cihazınızda bilgi saklama ve okuma |
| 2 | Sınırlı veriyle reklam seçme |
| 3 | Kişiselleştirilmiş reklam için profil oluşturma |
| 4 | Profilinize göre reklam gösterme |
| 5 | Kişiselleştirilmiş içerik için profil oluşturma |
| 6 | Profilinize göre içerik gösterme |
| 7 | Reklam performansını ölçme |
| 8 | İçerik performansını ölçme |
| 9 | Farklı kaynaklardan verileri birleştirip kitle analizi yapma |
| 10 | Hizmet geliştirme |
| 11 | Sınırlı veriyle içerik seçme |

**Özel özellikler:** 1 = Hassas konum verisi kullanma, 2 = Tanımlama için cihaz özelliklerini aktif tarama (parmak izi).

### Bilgi türleri — istek parametresi anahtar listesi (ilk sürüm)
Anahtar adları küçük harfe çevrilip karşılaştırılır. Liste denemelerde genişletilir.

| Bilgi türü | Kullanıcıya gösterilen ad | Örnek anahtarlar / ipuçları |
|---|---|---|
| sayfa | Ziyaret ettiğiniz sayfa | `dl`, `url`, `u`, `page`, `href`, `location`, `page_url`; değer sitenin kendi adresini içeriyorsa |
| referrer | Nereden geldiğiniz | `dr`, `ref`, `referrer`, `referer`; ayrıca `Referer` başlığı |
| kimlik | Sizi tanıyan kimlik numarası | `uid`, `cid`, `user_id`, `client_id`, `_ga`, `fbp`, `gclid`, `fbclid`, `anonymous_id`; ya da bir çerezin değeri istekte geçiyorsa |
| cihaz | Cihaz ve tarayıcı bilgisi | `sr`, `vp`, `ul`, `ua`, `screen`, `lang`, `platform`, `device` |
| konum | Konum | `lat`, `lon`, `lng`, `geo`, `city`; konum izni verildiyse |
| kisisel | E-posta / telefon (genelde şifrelenmiş) | `em`, `email`, `ph`, `phone` |
| ip | Yaklaşık konum (IP adresi) | Her istekte otomatik gider; raporda ayrıca açıklanır |

### Puanlama (A–E), ilk sürüm
- İzin vermeden takipçi var → **E**
- "Reddet" sonrası takipçi var → en fazla **D**
- "Reddet" sonrası **kimlik** veya **sayfa** bilgisi üçüncü tarafa gönderiliyor → ciddi bulgu, en fazla **D**
- Parmak izi scripti var → bir harf düşür
- "Reddet" ilk ekranda yok → bir harf düşür
- Hiçbiri yoksa → **A**

Kesin eşikler Faz 3'teki 30 sitelik denemeden sonra güncellenir ve rapora yazılır.

### Etik tarama kuralları (her zaman uyulacak)
- Aynı siteye arka arkaya istek atılmaz; siteler arası 5–10 sn bekleme.
- Yalnızca herkese açık sayfalar; giriş yapılmaz, hiçbir forma veri girilmez/gönderilmez.
- Bulgular "olası ihlal" olarak ifade edilir, hukuki hüküm verilmez.
- Site adları raporda danışmanla konuşmadan yayımlanmaz.

---

## 8. Claude Code için çalışma kuralları

Ekip Python'a yeni. Lütfen:

1. **Her kod parçasını Türkçe açıkla.** Ne yaptığını ve neden öyle yazıldığını kısaca anlat. Kodda Türkçe yorum kullan.
2. **Basit tut.** Sınıf hiyerarşileri, async, dekoratörler gibi ileri yapılardan kaçın; düz fonksiyonlar tercih et.
3. **Kapsamı genişletme.** Bölüm 2'de "kapsam dışı" olan bir şeyi önerme veya ekleme. 22 Kasım'dan sonra yeni özellik ekleme.
4. **Yeni kütüphane eklemeden önce sor.** Bölüm 3'teki liste dışına çıkma.
5. **Bölüm 5'teki JSON formatını ve tablo yapısını bozma.** Değişiklik gerekiyorsa önce söyle.
6. **Küçük adımlarla ilerle.** Bir seferde tek dosya veya tek fonksiyon; çalıştırıp test etmeden sonrakine geçme.
7. **Her yeni fonksiyon için en az bir pytest testi yaz.**
8. **Fonksiyon ve değişken adları Türkçe, ASCII karakterlerle** (`cerezleri_kaydet`, `takipci_bul`).
9. Sonunda kullanıcının çalıştırması gereken komutu açıkça yaz (`python scripts/toplu_tarama.py` gibi).
10. Satı ve Berivan aynı dosyada aynı anda çalışmasın; her biri kendi modülünde ve kendi branch'inde çalışır, pull request ile birleştirir.

---

## 9. Kaynaklar

- Tang, Bui, Shin — *Navigating Cookie Consent Violations Across the Globe*, USENIX Security 2025
- Bouhoula vd. — *Automated Large-Scale Analysis of Cookie Notice Compliance*, USENIX Security 2024
- Bollinger vd. — *Automating Cookie Consent and GDPR Violation Detection* (CookieBlock), USENIX Security 2022
- Gundelach, Herrmann — *Cookiescanner* (2023)
- Fouad vd. — *Missed by Filter Lists*, PoPETs 2020
- The Markup — *Blacklight*, How We Built a Real-Time Privacy Inspector (2020)
- KVKK — *Çerez Uygulamaları Hakkında Rehber* (2022)
- EDPB — *Cookie Banner Taskforce Report* (17 Ocak 2023)
- Playwright for Python: https://playwright.dev/python/
- Streamlit: https://streamlit.io
- Consent-O-Matic: https://github.com/cavi-au/Consent-O-Matic
- DuckDuckGo Tracker Radar: https://github.com/duckduckgo/tracker-radar
- EasyList / EasyPrivacy: https://easylist.to
