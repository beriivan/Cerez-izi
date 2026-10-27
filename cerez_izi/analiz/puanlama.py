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
