from cerez_izi.analiz.tcf import AMAC_ADLARI, tcf_adlari, tcf_ozeti


def test_tcf_adlari():
    assert tcf_adlari([1, 10], AMAC_ADLARI) == ["Cihazınızda bilgi saklama ve okuma", "Hizmet geliştirme"]
    assert tcf_adlari([99], AMAC_ADLARI) == ["Bilinmeyen amaç (99)"]


def test_tcf_ozeti():
    assert "ölçülemediği" in tcf_ozeti({"basarili": False})[0]
    assert "bulunamadı" in tcf_ozeti({"basarili": True, "tcf": None})[0]
    bos = {"var": True, "amaclar": [], "ozel_ozellikler": [], "sirket_sayisi": 0}
    assert "görünmüyor" in tcf_ozeti({"basarili": True, "tcf": bos})[0]
    dolu = {"var": True, "amaclar": [1, 2], "ozel_ozellikler": [1], "sirket_sayisi": 102}
    yazi, amaclar, ozellikler = tcf_ozeti({"basarili": True, "tcf": dolu})
    assert "2 amaç" in yazi and "102 şirkete" in yazi
    assert len(amaclar) == 2 and ozellikler == ["Hassas konum verisi kullanma"]
