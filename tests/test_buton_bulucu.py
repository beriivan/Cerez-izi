import sys
from pathlib import Path

# cerez_izi/olcum klasörünü import edebilmek için yola ekliyoruz
sys.path.append(str(Path(__file__).parent.parent / "cerez_izi" / "olcum"))

from buton_bulucu import (
    KABUL_KELIMELERI,
    REDDET_KELIMELERI,
    eslesme_bul,
    karsilastirma_metni,
)


def test_karsilastirma_metni_turkce_harfler():
    assert karsilastirma_metni("İSTANBUL") == "istanbul"
    assert karsilastirma_metni("ANLADIM") == "anladim"
    assert karsilastirma_metni("Anladım") == "anladim"
    assert karsilastirma_metni("I AGREE") == "i agree"
    # Fazla boşluklar teke iner, baştaki/sondaki boşluklar atılır
    assert karsilastirma_metni("  Tümünü   Reddet ") == "tümünü reddet"


def test_reddet_bulunur():
    metinler = ["Ayarlar", "Tümünü Reddet", "Tümünü Kabul Et"]
    assert eslesme_bul(metinler, REDDET_KELIMELERI) == 1


def test_kabul_bulunur():
    metinler = ["Ayarlar", "Tümünü Reddet", "Tümünü Kabul Et"]
    assert eslesme_bul(metinler, KABUL_KELIMELERI, REDDET_KELIMELERI) == 2


def test_buyuk_harf_ve_ingilizce():
    assert eslesme_bul(["ANLADIM"], KABUL_KELIMELERI, REDDET_KELIMELERI) == 0
    assert eslesme_bul(["I AGREE"], KABUL_KELIMELERI, REDDET_KELIMELERI) == 0
    assert eslesme_bul(["Accept all cookies"], KABUL_KELIMELERI, REDDET_KELIMELERI) == 0
    assert eslesme_bul(["Reject all"], REDDET_KELIMELERI) == 0


def test_kabul_etmiyorum_kabul_sayilmaz():
    # Sadece 'Kabul etmiyorum' varsa kabul butonu bulunmamalı
    assert eslesme_bul(["Kabul Etmiyorum"], KABUL_KELIMELERI, REDDET_KELIMELERI) is None
    # İkisi de varsa doğru olanı seçmeli
    assert eslesme_bul(["Kabul Etmiyorum", "Kabul Et"], KABUL_KELIMELERI, REDDET_KELIMELERI) == 1


def test_bulunamazsa_none():
    assert eslesme_bul(["Ayarlar", "Gizlilik"], REDDET_KELIMELERI) is None
    assert eslesme_bul([], KABUL_KELIMELERI) is None

def test_reddediyorum_ve_kabul_ediyorum_bulunur():
    from buton_bulucu import KABUL_KELIMELERI, REDDET_KELIMELERI, eslesme_bul

    yazilar = ["Tercihler", "Reddediyorum", "Kabul Ediyorum"]
    assert eslesme_bul(yazilar, REDDET_KELIMELERI) == 1
    assert eslesme_bul(yazilar, KABUL_KELIMELERI, ["Kabul etmiyorum"]) == 2
