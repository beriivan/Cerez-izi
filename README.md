<div align="center">

# 🍪 Çerez İzi

**Bir web sitesine girdiğinizde verileriniz kimlere gidiyor?**
**"Reddet" dediğinizde gerçekten duruyor mu?**

![Python](https://img.shields.io/badge/Python-3.12+-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Aray%C3%BCz-FF4B4B?logo=streamlit&logoColor=white)
![Playwright](https://img.shields.io/badge/Playwright-%C3%96l%C3%A7%C3%BCm-2EAD33)
![SQLite](https://img.shields.io/badge/SQLite-Veri-003B57?logo=sqlite&logoColor=white)

<img src="docs/ana_sayfa.png" alt="Çerez İzi ana sayfası" width="850">

</div>

## Nedir?

Çerez İzi, web sitelerinin çerez tercihlerinize ne kadar uyduğunu **ölçen** ve sonucu **sade Türkçe** ile gösteren bir gizlilik analiz aracıdır. Bilgisayar Mühendisliği bitirme projesi olarak geliştirilmiştir.

Her site üç ayrı, temiz tarayıcı oturumunda açılır ve sonuçlar karşılaştırılır:

| Durum | Ne yapılır? | Hangi soruya cevap verir? |
|---|---|---|
| 🔵 **İzin yok** | Hiçbir şeye tıklanmaz | Site daha izin almadan takip ediyor mu? |
| 🟣 **Reddet** | Çerez penceresinde "Reddet" tıklanır | Reddetmek işe yarıyor mu? |
| 🟢 **Kabul et** | Çerez penceresinde "Kabul et" tıklanır | Neye izin vermiş oluyorsunuz? |

## İlk bulgular

22 Aralık 2026'da beş kategoriden 99 Türk sitesi tarandı, 93'ü ölçülebildi:

- **%88'inde** hiçbir şeye tıklamadan takipçi şirketlere istek gitti (93 sitenin 82'si).
- **%87'sinde** "Reddet" dedikten sonra da takip sürdü ("Reddet" durumu ölçülebilen 46 sitenin 40'ı).
- Site başına, hiçbir şeye tıklamadan **ortalama 6,9 takipçi şirkete** istek gitti.

<div align="center">
<img src="docs/turkiye_paneli.png" alt="Türkiye Paneli: taranan sitelerin özeti" width="850">
<br><br>
<img src="docs/panel_grafikler.png" alt="İsteklerin kime gittiği ve kategorilere göre takip oranları" width="850">
</div>

> Bu sayılar **olası** ihlalleri gösterir, hukuki bir hüküm değildir. Bkz. [Sınırlar](#sınırlar).

## Özellikler

- **Site raporu:** A–E gizlilik notu, veri alan şirketler, ülkeler, çerezler ve üç durumun karşılaştırması
- **Hangi bilgileriniz gönderildi?** Ziyaret ettiğiniz sayfa, sizi tanıyan kimlik numarası, cihaz bilgisi gibi türler ve bunları kaç şirketin aldığı
- **Neye izin verdiniz?** Site IAB TCF standardını kullanıyorsa izin verilen amaçlar ve şirket sayısı
- **Türkiye paneli:** Bütün taramaların özeti, kategorilere göre takip oranları, aranabilir site tablosu
- **Yapay zekâ:** Listelerde bulunmayan alan adlarının takipçi olup olmadığının tahmini
- **Gizlilik rehberi:** Çerezler ve haklarınız hakkında kısa bilgiler

## Nasıl çalışır?

```mermaid
flowchart LR
    A[Site adresi] --> B[Playwright ile<br>3 temiz oturum]
    B --> C[Çerezler, istekler,<br>izin kaydı]
    C --> D[Şirket, ülke ve<br>bilgi türü eşleştirme]
    D --> E[A–E notu]
    E --> F[Streamlit raporu]
    D --> F
```

### Gizlilik notu

| Bulgu | Not |
|---|---|
| Hiçbir şeye tıklamadan takipçi şirkete istek gidiyor | **E** |
| Yalnızca "Reddet" sonrası takip sürüyor ya da kimlik/sayfa bilgisi gidiyor | **D** |
| Bunların hiçbiri yok | **A** |
| Site ölçülemedi | Not verilmez |

B ve C notları şu anki kurallarda kullanılmıyor.

## Kurulum

**Gerekenler:** Python 3.12 veya üstü ve Git.

**1. Projeyi indirin**

```bash
git clone https://github.com/beriivan/Cerez-izi.git
cd Cerez-izi
```

**2. Sanal ortamı kurun**

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # macOS / Linux
```

**3. Kütüphaneleri ve tarayıcıyı kurun**

```bash
pip install -r requirements.txt
playwright install chromium
```

**4. Şirket ve ülke listelerini ekleyin**

Bu listeler büyük olduğu için depoda yoktur. Onlarsız uygulama açılır ama şirketleri ve ülkeleri tanıyamaz.

| Liste | Ne için? | Nereye konur? |
|---|---|---|
| [DuckDuckGo Tracker Radar](https://github.com/duckduckgo/tracker-radar) içindeki `domains/GB` klasörü | Alan adı → şirket | `data/listeler/tracker-radar-GB/` |
| [DB-IP Country Lite](https://db-ip.com/db/download/ip-to-country-lite) (MMDB, arşivden çıkarılmış) | IP → ülke | `data/listeler/dbip-country-lite.mmdb` |

Tracker Radar'ın tamamını indirmeden yalnızca gereken klasörü almak için:

```bash
git clone --depth 1 --filter=blob:none --no-checkout https://github.com/duckduckgo/tracker-radar.git
git -C tracker-radar sparse-checkout set domains/GB
git -C tracker-radar config core.protectNTFS false
git -C tracker-radar checkout
```

Üçüncü satır yalnızca bu klasör için geçerlidir; depodaki bir dosya adı Windows'ta hata verdiği için gerekir. Ardından `tracker-radar/domains/GB` klasörünü `data/listeler/` içine taşıyıp adını `tracker-radar-GB` yapın.

## Kullanım

**Uygulamayı açmak için:**

```bash
python -m streamlit run app.py
```

Tarayıcıda http://localhost:8501 açılır. Ana sayfaya bir site adresi yazın; tarama 1–2 dakika sürer, bitince rapor kendiliğinden gelir. Türkiye Paneli taramalarla dolar, ilk kurulumda boştur.

**Diğer komutlar:**

| Komut | Ne yapar? |
|---|---|
| `python scripts/toplu_tarama.py 2` | `data/siteler.csv`'deki her kategoriden 2 site tarar, sonuçları `data/sonuclar/deneme30/` klasörüne yazar. Panelde görünmeleri için JSON dosyalarını `data/sonuclar/` içine kopyalayın. |
| `python -m cerez_izi.veri.veritabani` | Tarama sonuçlarını SQLite veritabanına yazar. Eski kayıtları silip baştan oluşturur. |
| `python -m pytest` | Testleri çalıştırır. |

## Proje yapısı

```
├── app.py                 # Uygulamanın girişi: menü ve ortak tasarım
├── ana_sayfa.py           # Ana sayfa
├── pages/                 # Site raporu, Türkiye paneli, yapay zekâ, rehber, hakkında
├── cerez_izi/
│   ├── olcum/             # Siteyi üç durumda açma, buton bulma, izin kaydını okuma
│   ├── analiz/            # Şirket, ülke, bilgi türü, çerez, izin ve not hesaplama
│   ├── ml/                # Bilinmeyen alan adlarını sınıflandıran model
│   └── veri/              # SQLite
├── scripts/               # Toplu tarama ve deneme betikleri
├── data/siteler.csv       # Taranan sitelerin listesi
└── tests/                 # pytest testleri
```

## Sınırlar

- Araç yalnızca tarayıcıdan **gönderileni** görür; şirketlerin bu veriyle ne yaptığını göremez.
- Her istek tek başına kişisel verinin toplandığını veya kötüye kullanıldığını kanıtlamaz.
- Bazı siteler otomatik tarayıcıyı engeller veya çerez penceresi bulunamaz. Bu durumlar "ölçülemedi" olarak gösterilir.
- Yapay zekâ modeli küçük bir veriyle eğitildi (147 alan adı, en iyi makro F1: 0,70). Tahminleri yaklaşıktır.
- Sonuçlar tarandığı günü yansıtır; siteler sonradan değişmiş olabilir.

**Etik:** Yalnızca herkese açık sayfalar taranır, giriş yapılmaz, form doldurulmaz ve toplu taramada siteler arasında beklenir. Raporda kimlik numarası gibi değerler gösterilmez, yalnızca bilgi türleri gösterilir.

## Ekip

| | Sorumluluk |
|---|---|
| **Satı Tunceli** | Ölçüm motoru ve yapay zekâ: sitelerin taranması, çerez penceresi, ağ trafiğinin kaydı, takipçi tahmin modeli |
| **Berivan Soruç** | Analiz ve arayüz: verilerin yorumlanması, puanlama, uygulama tasarımı |

## Kaynaklar

- Tang, Bui, Shin. *Navigating Cookie Consent Violations Across the Globe*, USENIX Security 2025. Projenin üç durumlu ölçüm yöntemi bu alandaki çalışmalara dayanır.
- KVKK. *Çerez Uygulamaları Hakkında Rehber*, 2022.
- [DuckDuckGo Tracker Radar](https://github.com/duckduckgo/tracker-radar), şirket bilgileri (CC BY-NC-SA 4.0).
- [IP Geolocation by DB-IP](https://db-ip.com), ülke bilgileri (CC BY 4.0).

Raporda görünen şirket logoları ve adları kendi sahiplerine aittir.
