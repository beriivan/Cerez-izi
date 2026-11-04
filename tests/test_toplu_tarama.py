import sys
from pathlib import Path

# scripts klasörünü import edebilmek için yola ekliyoruz
sys.path.append(str(Path(__file__).parent.parent / "scripts"))

import json

from toplu_tarama import (
    ozet_satiri_yap,
    ozet_yaz,
    ozetleri_topla,
    ozeti_say,
    siteleri_oku,
    siteleri_sec,
)


def durum(basarili=True, buton=None, tcf=None, izinler=(), istek_sayisi=0):
    d = {
        "basarili": basarili,
        "cerezler": [],
        "istekler": [{}] * istek_sayisi,
        "izin_istekleri": list(izinler),
        "tcf": tcf,
    }
    if buton:
        d["buton_yontemi"] = buton
    return d


def ornek_veri(hata=None):
    return {
        "url": "https://www.ornek.com",
        "durumlar": {
            "izin_yok": durum(istek_sayisi=3),
            "reddet": durum(buton="metin", istek_sayisi=2),
            "kabul_et": durum(buton="metin", tcf={"var": True}, izinler=["notifications"], istek_sayisi=5),
        },
        "hata": hata,
    }


def test_siteleri_oku(tmp_path):
    dosya = tmp_path / "siteler.csv"
    dosya.write_text("url,kategori,tur\nhttps://a.com,haber,ozel\n", encoding="utf-8-sig")
    assert siteleri_oku(dosya) == [{"url": "https://a.com", "kategori": "haber", "tur": "ozel"}]


def test_siteleri_sec():
    satirlar = [
        {"url": "a1", "kategori": "a"}, {"url": "a2", "kategori": "a"}, {"url": "a3", "kategori": "a"},
        {"url": "b1", "kategori": "b"}, {"url": "b2", "kategori": "b"},
    ]
    secilen = siteleri_sec(satirlar, kategori_basina=2)
    # Her kategoriden ilk ikisi, dosyadaki sırayla
    assert [s["url"] for s in secilen] == ["a1", "a2", "b1", "b2"]


def test_ozet_satiri_yap():
    satir = ozet_satiri_yap(ornek_veri(), "haber")
    assert satir["kategori"] == "haber"
    assert satir["reddet_buton"] == "metin"
    assert satir["kabul_buton"] == "metin"
    assert satir["tcf_var"] is True
    assert satir["izinler"] == "notifications"
    assert (satir["istek_izin_yok"], satir["istek_reddet"], satir["istek_kabul"]) == (3, 2, 5)
    assert satir["hata"] == ""


def test_ozet_satiri_hata_kisalir():
    satir = ozet_satiri_yap(ornek_veri(hata="x" * 200), "haber")
    assert len(satir["hata"]) == 80


def test_ozeti_say():
    satirlar = [
        {"hata": "", "reddet_buton": "metin", "kabul_buton": "metin", "tcf_var": True},
        {"hata": "", "reddet_buton": "bulunamadi", "kabul_buton": "metin", "tcf_var": False},
        {"hata": "zaman asimi", "reddet_buton": "bulunamadi", "kabul_buton": "bulunamadi", "tcf_var": False},
    ]
    assert ozeti_say(satirlar) == {
        "toplam": 3, "hatali": 1, "reddet_bulundu": 1, "kabul_bulundu": 2, "tcf_var": 1,
    }


def test_ozeti_say_bos_liste():
    assert ozeti_say([])["toplam"] == 0


def test_ozet_yaz_ve_ozetleri_topla(tmp_path):
    # Önce bir JSON dosyası yazıp özetini çıkarıyoruz
    with open(tmp_path / "ornek.com.json", "w", encoding="utf-8") as f:
        json.dump(ornek_veri(), f)
    siteler = [
        {"url": "https://www.ornek.com", "kategori": "haber"},
        {"url": "https://www.yok.com", "kategori": "haber"},  # taranmamış site atlanır
    ]
    satirlar = ozetleri_topla(siteler, klasor=tmp_path)
    assert len(satirlar) == 1
    ozet_yaz(satirlar, tmp_path / "ozet.csv")
    metin = (tmp_path / "ozet.csv").read_text(encoding="utf-8-sig")
    assert metin.startswith("kategori,url,")
    assert "https://www.ornek.com" in metin


def test_artiklari_temizle(monkeypatch):
    cagrilar = []
    monkeypatch.setattr(toplu_tarama.os, "system", lambda komut: cagrilar.append(komut) or 0)
    toplu_tarama.tarayici_artiklarini_temizle()
    # Windows'ta tek komut çalıştırılır, diğer sistemlerde hiçbiri
    assert len(cagrilar) == (1 if sys.platform == "win32" else 0)


    import subprocess

import toplu_tarama
from toplu_tarama import hata_kaydi_yaz, siteyi_sinirli_surede_tara, sonuc_dosyasi_yolu


def test_sonuc_dosyasi_yolu(tmp_path):
    assert sonuc_dosyasi_yolu("https://www.ornek.com", tmp_path) == tmp_path / "ornek.com.json"


def test_hata_kaydi_yaz(tmp_path):
    dosya = hata_kaydi_yaz("https://www.ornek.com", tmp_path, "Zaman aşımı")
    with open(dosya, encoding="utf-8") as f:
        veri = json.load(f)
    assert veri["hata"] == "Zaman aşımı"
    assert veri["durumlar"]["izin_yok"]["basarili"] is False
    assert veri["durumlar"]["reddet"]["buton_yontemi"] == "bulunamadi"
    # Özet tablosu bu kaydı okuyup hatalı site olarak sayabilmeli
    satir = ozet_satiri_yap(veri, "kamu")
    assert satir["hata"] == "Zaman aşımı"
    assert ozeti_say([satir])["hatali"] == 1


def test_sinirli_sure_zaman_asimi(tmp_path, monkeypatch):
    def sahte_run(komut, timeout):
        raise subprocess.TimeoutExpired(komut, timeout)

    monkeypatch.setattr(toplu_tarama.subprocess, "run", sahte_run)
    assert siteyi_sinirli_surede_tara("https://www.ornek.com", tmp_path, sure_sn=1) == "zaman_asimi"
    veri = json.loads((tmp_path / "ornek.com.json").read_text(encoding="utf-8"))
    assert "Zaman aşımı" in veri["hata"]


def test_sinirli_sure_cokme(tmp_path, monkeypatch):
    # Süreç sonuç dosyası yazmadan biterse "cokme" kaydı yazılmalı
    monkeypatch.setattr(toplu_tarama.subprocess, "run", lambda komut, timeout: None)
    assert siteyi_sinirli_surede_tara("https://www.ornek.com", tmp_path, sure_sn=1) == "cokme"
    veri = json.loads((tmp_path / "ornek.com.json").read_text(encoding="utf-8"))
    assert "yazmadan" in veri["hata"]


import subprocess

import toplu_tarama
from toplu_tarama import hata_kaydi_yaz, siteyi_sinirli_surede_tara, sonuc_dosyasi_yolu


def test_sonuc_dosyasi_yolu(tmp_path):
    assert sonuc_dosyasi_yolu("https://www.ornek.com", tmp_path) == tmp_path / "ornek.com.json"


def test_hata_kaydi_yaz(tmp_path):
    dosya = hata_kaydi_yaz("https://www.ornek.com", tmp_path, "Zaman aşımı")
    with open(dosya, encoding="utf-8") as f:
        veri = json.load(f)
    assert veri["hata"] == "Zaman aşımı"
    assert veri["durumlar"]["izin_yok"]["basarili"] is False
    assert veri["durumlar"]["reddet"]["buton_yontemi"] == "bulunamadi"
    # Özet tablosu bu kaydı okuyup hatalı site olarak sayabilmeli
    satir = ozet_satiri_yap(veri, "kamu")
    assert satir["hata"] == "Zaman aşımı"
    assert ozeti_say([satir])["hatali"] == 1


def test_sinirli_sure_zaman_asimi(tmp_path, monkeypatch):
    def sahte_run(komut, timeout):
        raise subprocess.TimeoutExpired(komut, timeout)

    monkeypatch.setattr(toplu_tarama.subprocess, "run", sahte_run)
    assert siteyi_sinirli_surede_tara("https://www.ornek.com", tmp_path, sure_sn=1) == "zaman_asimi"
    veri = json.loads((tmp_path / "ornek.com.json").read_text(encoding="utf-8"))
    assert "Zaman aşımı" in veri["hata"]


def test_sinirli_sure_cokme(tmp_path, monkeypatch):
    # Süreç sonuç dosyası yazmadan biterse "cokme" kaydı yazılmalı
    monkeypatch.setattr(toplu_tarama.subprocess, "run", lambda komut, timeout: None)
    assert siteyi_sinirli_surede_tara("https://www.ornek.com", tmp_path, sure_sn=1) == "cokme"
    veri = json.loads((tmp_path / "ornek.com.json").read_text(encoding="utf-8"))
    assert "yazmadan" in veri["hata"]


