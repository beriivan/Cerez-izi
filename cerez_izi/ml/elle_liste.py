# Elle hazırlanmış "takipçi değil" alan adları (etiket 0).
# Tracker Radar'da "Bilinmiyor" çıkan, ama açıkça CDN / yazı tipi / görsel / oynatıcı altyapısı olan alan adları.
# Bu liste model sonuçlarına bakılmadan hazırlandı (raporda belirtilecek).
# Yalnızca listede etiketi olmayan alan adları için kullanılır; Tracker Radar etiketi varsa o geçerlidir.
ELLE_SIFIR = {
    "cdnfonts.com",             # yazı tipi CDN'i
    "cloudfront.net",           # Amazon CDN
    "b-cdn.net",                # Bunny CDN
    "bunny.net",                # Bunny CDN
    "ercdn.net",                # CDN
    "mncdn.com",                # CDN
    "ampproject.org",           # AMP kütüphanesi
    "ssl-images-amazon.com",    # Amazon görsel sunucusu
    "media-amazon.com",         # Amazon görsel sunucusu
    "amazonaws.com",            # Amazon depolama
    "googleapis.com",           # Google yazı tipi / kütüphane sunucusu
    "github.io",                # statik sayfa barındırma
    "plyr.io",                  # video oynatıcı kütüphanesi
    "pravatar.cc",              # örnek avatar görselleri
}


# İkinci parti: alan adı listesine bakılarak seçildi, model tahminlerine bakılmadı.
# Kural: Tracker Radar'da olmayan, sitenin kendi sunucusu olan, sadece resim/stil/script veren adresler.
ELLE_SIFIR_2 = {
    "hurimg.com",
    "sozcucdn.com",
    "milimaj.com",
    "mmst.eu",
    "migrosone.com",
    "mynet.com.tr",
}
