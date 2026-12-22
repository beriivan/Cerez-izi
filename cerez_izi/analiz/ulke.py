# Çerez İzi - Ülke tespiti
# Görevi: IP adresinden ülkeyi bulmak.
# Veri kaynağı: IP Geolocation by DB-IP (https://db-ip.com), CC BY 4.0 lisans

from pathlib import Path
import geoip2.database
import geoip2.errors
from cerez_izi.analiz.takipci import sitenin_kendisi

from cerez_izi.olcum.tarayici import alan_adi_ayirici

KOK_KLASOR = Path(__file__).resolve().parent.parent.parent
ULKE_DOSYASI = KOK_KLASOR / "data" / "listeler" / "dbip-country-lite.mmdb"


def ulke_bul(ip, okuyucu):
    try:
        return okuyucu.country(ip).country.iso_code
    except (geoip2.errors.AddressNotFoundError, ValueError):
        return None


def ulkeleri_say(istekler, site_alan_adi, ip_ulke):
    ulkeler = {}
    for istek in istekler:
        alan_adi = istek["alan_adi"]
        if sitenin_kendisi(alan_adi, site_alan_adi):
            continue

        ulke = ip_ulke.get(istek.get("ip")) or "Bilinmiyor"

        if ulke not in ulkeler:
            ulkeler[ulke] = set()

        ulkeler[ulke].add(alan_adi)

        # Kümeleri sayılara çeviriyoruz
    sayilar = {}
    for ulke, alan_adlari in ulkeler.items():
        sayilar[ulke] = len(alan_adlari)
    return sayilar


def ip_ulkeleri_bul(istekler, okuyucu):
    ip_ulke = {}
    for istek in istekler:
        ip = istek.get("ip")
        if not ip or ip in ip_ulke:
            continue

        ip_ulke[ip] = ulke_bul(ip, okuyucu)
    return ip_ulke


# Ülke kodlarının Türkçe adları (taramalarda çıkan ülkeler).
ULKE_ADLARI = {
    "US": "ABD",
    "CA": "Kanada",
    "TR": "Türkiye",
    "DE": "Almanya",
    "NL": "Hollanda",
    "IE": "İrlanda",
    "SG": "Singapur",
    "FR": "Fransa",
    "RU": "Rusya",
    "GB": "Birleşik Krallık",
    "CZ": "Çekya",
    "PL": "Polonya",
    "SE": "İsveç",
    "DK": "Danimarka",
    "JP": "Japonya",
    "IT": "İtalya",
    "RO": "Romanya",
    "CH": "İsviçre",
    "ZA": "Güney Afrika",
    "UA": "Ukrayna",
    "AE": "Birleşik Arap Emirlikleri",
    "BG": "Bulgaristan",
    "AT": "Avusturya",
    "ES": "İspanya",
    "IL": "İsrail",
    "LU": "Lüksemburg",
}


def ulke_adi_bul(kod):
    # Kod sözlükte varsa Türkçe adı, yoksa kodun kendisi (örn. "BR"); "Bilinmiyor" aynen kalır.
    return ULKE_ADLARI.get(kod, kod)




# Haritadaki noktalar için ülkelerin yaklaşık ortası: (enlem, boylam)
ULKE_KONUMLARI = {
    "US": (39, -98), "CA": (56, -106), "TR": (39, 35), "DE": (51, 10),
    "NL": (52, 5), "IE": (53, -8), "SG": (1, 104), "FR": (46, 2),
    "RU": (60, 90), "GB": (54, -2), "CZ": (50, 15), "PL": (52, 19),
    "SE": (62, 15), "DK": (56, 10), "JP": (36, 138), "IT": (43, 12),
    "RO": (46, 25), "CH": (47, 8), "ZA": (-29, 24), "UA": (49, 32),
    "AE": (24, 54), "BG": (43, 25), "AT": (47, 14),
    "ES": (40, -4), "IL": (31, 35), "LU": (50, 6),
}


def ulke_yuzdeleri(ulke_sayilari):
    # Gelen örnek: {"DE": 3, "US": 5, "FR": 2}
    # Dönen örnek: [("US", 50), ("DE", 30), ("FR", 20)]
    toplam = sum(ulke_sayilari.values())  # values() yalnızca sayıları verir, sum() toplar: 10

    # items() ülke ve sayıyı ikili verir: ("US", 5)
    # sorted() sıralar; lambda u: -u[1] "ikilinin sayısına göre, büyükten küçüğe" demek
    sirali = sorted(ulke_sayilari.items(), key=lambda u: -u[1])

    sonuc = []  # hazırladığımız satırları bu boş listeye koyacağız
    for kod, sayi in sirali:  # bütün ülkeleri tek tek geziyoruz
        sonuc.append((kod, round(100 * sayi / toplam)))  # yüzdeyi hesapla, round() ile yuvarla, listeye ekle
    return sonuc  # hazır listeyi geri ver
