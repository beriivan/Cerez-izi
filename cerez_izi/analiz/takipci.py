# Çerez İzi - Takipçi eşleştirme
# Görevi: alan adından şirketi ve kategoriyi bulmak.


import json
from pathlib import Path




# Proje kök klasörü: bu dosya cerez_izi/analiz/ içinde, üç klasör yukarısı kök
KOK_KLASOR=Path(__file__).resolve().parent.parent.parent
TRACKER_RADAR_KLASORU=KOK_KLASOR/"data"/"listeler"/"tracker-radar-GB"

def tracker_radar_oku(klasor=TRACKER_RADAR_KLASORU):
    """Tracker Radar dosyalarını okur ve {alan adı: {şirket, kategoriler}} sözlüğü döndürür."""
    liste ={}
    for dosya in Path(klasor).glob("*.json"):
        try :
            with open (dosya,encoding="utf8") as file :
                veri=json.load(file)

        except Exception :
            continue
        alan_adi = veri.get("domain")
        if not alan_adi:
                    continue

        sahip=veri.get("owner") or{}
        liste[alan_adi]={
            "sirket":sahip.get("displayName")or sahip.get("name"),
            "kategoriler":veri.get("categories",[])}


    return liste



def takipci_bul(alan_adi, liste):
    """Alan adını listede arar. Bulursa şirket ve kategorileri, bulamazsa 'Bilinmiyor' döndürür."""
    # Küçük harfe çevir ve baştaki noktayı at: '.Reklam.com' -> 'reklam.com'
    alan_adi = alan_adi.lower().lstrip(".")
    if alan_adi in liste:
        return liste[alan_adi]
    return {"sirket": "Bilinmiyor", "kategoriler": []}

def durum_sirketleri(istekler,site_alan_adi,liste):
    sirketler=set()
    for istek in istekler:
        alan_adi = istek["alan_adi"]
        if alan_adi ==site_alan_adi:
            continue

        sirket = takipci_bul(alan_adi, liste)["sirket"]
        if sirket=="Bilinmiyor":
            sirket=alan_adi
        sirketler.add(sirket)
    return sirketler




if __name__ == "__main__":

    # Dosya doğrudan çalıştırılınca ODTÜ taramasındaki isteklere bakar
    liste = tracker_radar_oku()
    with open(KOK_KLASOR / "data" / "sonuclar" / "metu.edu.tr.json", encoding="utf-8") as f:
        tarama = json.load(f)

    # set: aynı alan adı tekrar tekrar geçse de bir kere tutar
    alan_adlari = set()
    for istek in tarama["durumlar"]["izin_yok"]["istekler"]:
        alan_adlari.add(istek["alan_adi"])

    for alan_adi in sorted(alan_adlari):
        bilgi = takipci_bul(alan_adi, liste)
        print(alan_adi, "->", bilgi["sirket"], bilgi["kategoriler"])
