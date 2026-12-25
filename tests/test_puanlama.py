import sys
from pathlib import Path
from cerez_izi.analiz.puanlama import not_hesapla, ozet_yaz

# Proje kökünü yola ekliyoruz ki cerez_izi paketini import edebilelim
sys.path.append(str(Path(__file__).resolve().parent.parent))

from cerez_izi.analiz.puanlama import not_hesapla


def test_hicbir_sey_yoksa_a():
    # Hiç takipçi yok: not A, neden yok.
    harf, nedenler = not_hesapla(0, 0, set())
    assert harf == "A"
    assert nedenler == []


def test_tiklamadan_takipci_varsa_e():
    # Kural 1: hiçbir şeye tıklamadan takipçi var -> E.
    harf, nedenler = not_hesapla(5, None, set())
    assert harf == "E"
    assert len(nedenler) == 1


def test_reddet_sonrasi_takipci_varsa_en_fazla_d():
    # Kural 2: tıklamadan takipçi yok ama "Reddet" sonrası var -> D.
    harf, nedenler = not_hesapla(0, 3, set())
    assert harf == "D"
    assert len(nedenler) == 1


def test_reddet_sonrasi_kimlik_gidiyorsa_en_fazla_d():
    # Kural 3: "Reddet" sonrası kimlik bilgisi gidiyor -> D (sayfa bilgisi için de aynı).
    harf, nedenler = not_hesapla(0, 0, {"kimlik"})
    assert harf == "D"
    harf, nedenler = not_hesapla(0, 0, {"sayfa"})
    assert harf == "D"
    # Cihaz bilgisi tek başına notu etkilemez.
    harf, nedenler = not_hesapla(0, 0, {"cihaz"})
    assert harf == "A"


def test_hepsi_birlikte_e_ve_uc_neden():
    # Üç kural birden geçerli: not E (en kötüsü), üç neden listelenir.
    harf, nedenler = not_hesapla(87, 76, {"kimlik", "sayfa"})
    assert harf == "E"
    assert len(nedenler) == 3

def test_ozet_yaz_reddet_sonrasi_veri_gidiyor():
    # 87 şirket, reddet sonrası 76 şirket ve kimlik gidiyor.
    ozet = ozet_yaz(87, 76, {"kimlik"})
    assert "87 şirkete" in ozet
    assert "76 şirkete" in ozet
    assert "kimlik numaranız" in ozet


def test_ozet_yaz_temiz_site():
    # Hiç takipçi yok: "gitmedi" cümleleri, kimlik/sayfa cümlesi yok.
    ozet = ozet_yaz(0, 0, set())
    assert "gitmedi" in ozet
    assert "gönderildi" not in ozet


def test_ozet_yaz_reddet_olculemedi():
    # Reddet ölçülemediyse (None) bunu söylemeli.
    assert "ölçülemedi" in ozet_yaz(5, None, set())


def test_ozet_yaz_olculemedi():
    from cerez_izi.analiz.puanlama import ozet_yaz
    assert "ölçülemedi" in ozet_yaz(None, None, set())


def test_karsilastirma_yazisi():
    from cerez_izi.analiz.puanlama import karsilastirma_yazisi
    assert "ölçülemedi" in karsilastirma_yazisi("—", None, None, None)
    assert "karşılaştıramıyoruz" in karsilastirma_yazisi("E", 5, None, None)
    assert "olası bir ihlaldir" in karsilastirma_yazisi("E", 5, 5, 8)
    assert "Ama" in karsilastirma_yazisi("D", 0, 1, 1)  # başta takip yok, Reddet'ten sonra var
    assert "azalıyor ama bitmiyor" in karsilastirma_yazisi("E", 5, 2, 8)
    assert "takipçi görülmüyor" in karsilastirma_yazisi("E", 5, 0, 8)
    assert "8" in karsilastirma_yazisi("E", 5, 5, 8)
