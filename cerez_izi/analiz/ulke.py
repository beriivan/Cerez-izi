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
}


def ulke_adi_bul(kod):
    # Kod sözlükte varsa Türkçe adı, yoksa kodun kendisi (örn. "BR"); "Bilinmiyor" aynen kalır.
    return ULKE_ADLARI.get(kod, kod)