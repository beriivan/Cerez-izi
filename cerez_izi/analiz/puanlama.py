# Çerez İzi - Puanlama
# Görevi: bir sitenin taramasına A-E arası gizlilik notu vermek.

# Harfleri sıra numarasıyla tutuyoruz: 0 = A (en iyi), 4 = E (en kötü).
HARFLER = "ABCDE"


def not_hesapla(izin_yok_sayisi, reddet_sayisi, reddet_bilgi_turleri):
    # Başta en iyi nottan (A) başlıyoruz, kurallar notu kötüleştirir.
    sira = 0
    # Notun nedenlerini bu listede topluyoruz.
    nedenler = []

    # Kural 1: Hiçbir şeye tıklamadan takipçi varsa not en kötü (E).
    if izin_yok_sayisi > 0:
        sira = max(sira, 4)
        nedenler.append("Hiçbir şeye tıklamadan takipçi şirketlere veri gitti.")

    # Kural 2: "Reddet" sonrası takipçi varsa not en fazla D (sıra 3).
    # reddet_sayisi None ise "Reddet" ölçülememiştir, o zaman bu kural işlemez.
    if reddet_sayisi is not None and reddet_sayisi > 0:
        sira = max(sira, 3)
        nedenler.append("\"Reddet\" dedikten sonra da takipçi şirketlere veri gitmeye devam etti.")

    # Kural 3: "Reddet" sonrası kimlik ya da sayfa bilgisi gidiyorsa not en fazla D (sıra 3).
    if "kimlik" in reddet_bilgi_turleri or "sayfa" in reddet_bilgi_turleri:
        sira = max(sira, 3)
        nedenler.append("\"Reddet\" dedikten sonra da kimlik numaranız veya ziyaret ettiğiniz sayfa gönderildi.")

    # Sıra numarasını harfe çeviriyoruz: HARFLER[4] = "E".
    return HARFLER[sira], nedenler
def ozet_yaz(izin_yok_sayisi, reddet_sayisi,reddet_bilgi_turleri):
    cumleler=[]
    #hiçbir seye tıklanmadan ne oldu
    if izin_yok_sayisi is None:  # None = ölçülemedi
        return "Bu site ölçülemedi, bu yüzden bir değerlendirme yapamıyoruz."
    if izin_yok_sayisi > 0:
        cumleler.append(f"Siteye girer girmez, hiçbir şeye tıklamadan {izin_yok_sayisi} şirkete istek gitti.")
    else:
        cumleler.append("Siteye girer girmez takipçi şirketlere istek gitmedi.")

    # İkinci cümle: "Reddet" dedikten sonra ne oldu? None = ölçülemedi.
    if reddet_sayisi is None :
        cumleler.append("\"Reddet\" durumu ölçülemedi.")
    elif reddet_sayisi > 0:
        cumleler.append(
            f"\"Reddet\" dediğinizde bile {reddet_sayisi} şirkete istek gitmeye devam etti. Bu olası bir ihlaldir.")
    else:
        cumleler.append("\"Reddet\" dedikten sonra takipçi şirketlere istek gitmedi.")

        # Üçüncü cümle: "Reddet" sonrası hangi önemli bilgiler gitti?
    gidenler = []
    if "kimlik" in reddet_bilgi_turleri:
        gidenler.append("sizi tanıyan kimlik numaranız")
    if "sayfa" in reddet_bilgi_turleri:
        gidenler.append("ziyaret ettiğiniz sayfa")
    if gidenler:
        cumleler.append("\"Reddet\" sonrası " + " ve ".join(gidenler) + " da gönderildi.")

    # Cümleleri tek bir yazıda birleştiriyoruz.
    return " ".join(cumleler)


def karsilastirma_yazisi(harf, izin_yok, reddet, kabul_et):
    # Üç durumdaki takipçi şirket sayılarını karşılaştırıp sade bir değerlendirme yazar. None = ölçülemedi.
    if izin_yok is None:
        return "Bu site ölçülemedi, bu yüzden bir değerlendirme yapamıyoruz."
    cumleler = [f"Bu sitenin gizlilik notu {harf}."]

    if izin_yok > 0:
        cumleler.append(f"Hiçbir şeye tıklamadan {izin_yok} takipçi şirkete istek gidiyor.")
    else:
        cumleler.append("Hiçbir şeye tıklamadan takipçi şirketlere istek gitmiyor.")

    if reddet is None:
        cumleler.append("\"Reddet\" ölçülemediği için seçiminizin fark yaratıp yaratmadığını karşılaştıramıyoruz.")
    elif reddet == 0:
        cumleler.append("\"Reddet\" dediğinizde takipçi görülmüyor.")
    elif izin_yok == 0:  # başta takip yoktu, "Reddet"ten sonra başladı
        cumleler.append(f"Ama \"Reddet\" dediğinizde {reddet} takipçi şirkete istek gidiyor. Bu olası bir ihlaldir.")
    elif reddet < izin_yok:
        cumleler.append(f"\"Reddet\" dediğinizde takip azalıyor ama bitmiyor ({reddet} şirket). Bu olası bir ihlaldir.")
    else:
        cumleler.append(f"\"Reddet\" demeniz takibi azaltmıyor ({reddet} şirket). Bu olası bir ihlaldir.")

    if kabul_et is not None:
        cumleler.append(f"\"Kabul et\" dediğinizde {kabul_et} takipçi şirkete istek gidiyor.")
    return " ".join(cumleler)
