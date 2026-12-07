# Çerez İzi — Görev Takibi

**Teslim:** 20 Aralık 2026 | **Özellik dondurma:** 22 Kasım 2026

**Nasıl kullanılır:** Görevi bitirince Durum sütununda ⬜ yerine ✅ yaz, kaydet, commit + push et. Çalışmaya başlarken `git pull` yap.

**Kim:** Satı = ölçüm motoru, Berivan = analiz + arayüz, İkisi = ortak

---

## Faz 0 — Kurulum ve öğrenme (19–25 Ekim)

| Görev | Kim | Durum |
|---|---|---|
| GitHub reposu, iki kişi de erişebiliyor | İkisi | ✅ |
| Dosya yapısı oluşturuldu (boş dosyalar dahil) | İkisi | ✅ |
| `requirements.txt`, `.gitignore`, `README.md` | İkisi | ✅ |
| `data/siteler.csv`: 5 kategori × 20 site | İkisi | ✅ |
| Playwright ile bir siteyi açıp başlığını yazdıran script | Satı | ✅ |
| CSV'yi tablo + grafik gösteren Streamlit sayfası | Berivan | ✅ |
| `streamlit run app.py` kendi bilgisayarında çalışıyor | Satı | ✅ |
| Playwright scripti kendi bilgisayarında çalışıyor | Berivan | ✅ |

## Faz 1 — Tek site uçtan uca (26 Ekim – 1 Kasım)

| Görev | Kim | Durum |
|---|---|---|
| `tarayici.py`: siteyi "izin yok" durumunda açar, 10 sn bekler, çerez ve istekleri JSON'a yazar | Satı |  ✅ |
| `1_Site_Raporu.py`: JSON'u okuyup çerez ve istek tablolarını gösterir (örnek veriyle) | Berivan | ✅ |
| Sayfayı gerçek tarama JSON'uyla dene | Berivan | ✅  |
| **Bitti sayılır:** bir site adresi → JSON → ekranda tablo | İkisi | ✅ |

## Faz 2 — Üç durum ve takipçi eşleştirme (2–8 Kasım)

| Görev | Kim | Durum |
|---|---|---|
| `buton_bulucu.py`: metin arama (bekleyerek) + pencere türü. Consent-O-Matic ve `__tcfapi` yapılmadı (ekip kararı) | Satı | ✅ |
| `tarayici.py` üç durumu ayrı temiz oturumlarda çalıştırır | Satı | ✅ |
| URL parametreleri, POST gövdesi ve referrer'ı JSON'a kaydeder | Satı | ✅ |
| `tcf_okuyucu.py`: `__tcfapi('getTCData')` ile izin kaydı | Satı | ✅|
| Tarayıcı izin isteklerini (konum, bildirim, kamera, mikrofon) yakalar | Satı | ✅ |
| `takipci.py`: alan adı → şirket + kategori (Tracker Radar, EasyPrivacy) | Berivan | ✅ |
| `veritabani.py`: `taramalar` tablosu (oluştur, kaydet, oku) + testleri | Berivan | ✅ |
| `veritabani.py`: diğer tablolar (`takipciler` vb.) + JSON'u veritabanına yazan fonksiyon | Berivan | ✅ |
| Testler: `test_takipci.py`, `test_buton_bulucu.py` | İkisi | ✅ |
| **Bitti sayılır:** 5 sitede üç durumun karşılaştırması veritabanında | İkisi | ⬜ |

## Faz 3 — Analiz, puanlama, rapor ekranı (9–15 Kasım)

| Görev | Kim | Durum |
|---|---|---|
| `bilgi_turleri.py`: istek parametreleri → bilgi türü | Berivan |✅  |
| `ulke.py` (DB-IP Lite Country, GeoLite2 yerine) + `test_ulke.py` | Berivan | ✅ |
| `puanlama.py` (A–E notu) + `test_puanlama.py` | Berivan | ✅ |
| Rapor sayfası: gizlilik notu + üç durum kartı | Berivan | ✅ |
| Rapor sayfası: "Hangi bilgileriniz gönderildi?" tablosu | Berivan | ✅ |
| Rapor sayfası: şirket tablosu ("Verileriniz hangi şirketlere gitti?") | Berivan | ✅ |
| Rapor sayfası: "Kısaca" sade Türkçe özet | Berivan | ✅ |
| Rapor sayfası: "Neye izin verdiniz?" (TCF amaçları) | Berivan | ⬜ |
| Rapor sayfası: tarayıcı izinleri | Berivan | ✅ |
| Rapor sayfası: ülkeler | Berivan | ✅ |
| Rapor sayfası: sorunlar / bulgular listesi | Berivan | ⬜ |
| Test: `test_bilgi_turleri.py` | Berivan | ✅ |
| `parmak_izi.py` (opsiyonel) | Satı | ⬜ |
| `toplu_tarama.py` ile 30 sitelik deneme taraması | Satı | ✅ |
| **KONTROL NOKTASI 1:** 30 sitenin raporu ekranda görüntülenebiliyor | İkisi | ✅ |

## Faz 4 — Toplu tarama ve Türkiye paneli (16–22 Kasım)

| Görev | Kim | Durum |
|---|---|---|
<<<<<<< HEAD
| 200–300 site taranır (siteler arası 5–10 sn bekleme) | Satı | ⬜ |
| `2_Turkiye_Paneli.py`: özet kartlar, not dağılımı, kategori grafiği, site tablosu | Berivan | ✅ |
| Takipçi tanımı: yalnızca Reklam + İstatistik (`durum_takipcileri`), panel ve rapor aynı sayımı kullanıyor | Berivan | ✅ |
| `2_Turkiye_Paneli.py`: en sık paylaşılan bilgi türleri, TCF ortalamaları | Berivan | ⬜ |
=======
| 200–300 site taranır (siteler arası 5–10 sn bekleme)100 site taranır (200–300 yerine, ekip kararı | Satı | ✅  |
| `2_Turkiye_Paneli.py`: özet kartlar, en sık paylaşılan bilgi türleri, TCF ortalamaları, kategori grafiği, site tablosu | Berivan | ⬜ |
>>>>>>> 9b3ff1d481054dc0167996b8d42b5bf09c6ca12a
| **KONTROL NOKTASI 2 (22 Kasım):** zorunlu özellikler (ML hariç) çalışıyor, ÖZELLİK DONDURMA | İkisi | ⬜ |

## Faz 5 — Yapay zekâ (23–29 Kasım)

| Görev | Kim | Durum |
|---|---|---|
| `ozellikler.py`: alan adı başına özellikler | İkisi | ✅  |
| Etiketler: takipçi = 1, CDN/font/görsel = 0 | İkisi | ⬜ |
| `model.py`: lojistik regresyon + LightGBM; precision, recall, F1 | İkisi | ⬜ |
| Kural tabanlı karanlık desen kontrolü (opsiyonel) | Berivan | ⬜ |
| **Bitti sayılır:** model sonuç tablosu ve tahminler | İkisi | ⬜ |

## Faz 6 — Doğrulama ve test (30 Kasım – 6 Aralık)

| Görev | Kim | Durum |
|---|---|---|
| 30 site elle kontrol (geliştirici araçları) | Satı | ⬜ |
| Aynı siteler farklı günde tekrar taranır | Satı | ⬜ |
| 10–15 kişiyle kullanıcı testi | Berivan | ⬜ |
| Hata düzeltme | İkisi | ⬜ |
| **Bitti sayılır:** sonuç tabloları ve grafikler rapora hazır | İkisi | ⬜ |

## Faz 7 — Rapor ve teslim (7–20 Aralık)

| Görev | Kim | Durum |
|---|---|---|
| 13 Aralık: rapor taslağı danışmana (KONTROL NOKTASI 3) | İkisi | ⬜ |
| README: kurulum ve çalıştırma adımları güncel | İkisi | ⬜ |
| Sunum ve demo provası | İkisi | ⬜ |
| **20 Aralık: TESLİM** | İkisi | ⬜ |
