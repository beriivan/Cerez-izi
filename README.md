# Çerez İzi (Cookie Trace)

**Çerez İzi**, web sitelerinde çerezler kabul edildiğinde veya reddedildiğinde gerçekleşen veri aktarımını inceleyen bir gizlilik analiz aracıdır. Proje, hangi şirketlerin veri toplama veya aktarma süreçlerine dahil olduğunu ve bu şirketlerin hangi ülkelerle ilişkili olduğunu analiz ederek sonuçları kullanıcıya sade ve anlaşılır Türkçe ile sunmayı amaçlar.

Kullanıcıların çerez tercihlerinin gizlilik üzerindeki etkilerini daha iyi anlamalarını sağlamayı hedefleyen Çerez İzi, teknik ağ verilerini herkesin anlayabileceği bilgilere dönüştürür.

## Projenin Amacı

- Çerezler kabul edildiğinde ve reddedildiğinde gerçekleşen ağ trafiğini karşılaştırmak.
- Veri aktarımına dahil olan şirketleri ve tespit edilebildiği ölçüde ilişkili ülkeleri belirlemek.
- Çerez tercihlerinin veri paylaşımı ve gizlilik üzerindeki olası etkilerini incelemek.
- Teknik analiz sonuçlarını sade Türkçe açıklamalarla kullanıcıya sunmak.

## Ekip ve Sorumluluklar

- **Satı Tunceli — Ölçüm Motoru:** Web sitelerinin tarayıcı üzerinden incelenmesi, çerez senaryolarının uygulanması ve ağ trafiğinin ölçülmesi.
- **Berivan Soruç — Analiz ve Arayüz:** Elde edilen verilerin analiz edilmesi, sonuçların anlamlandırılması ve kullanıcı dostu arayüzün geliştirilmesi.

## Kullanılan Teknolojiler

- Python
- Streamlit
- Playwright
- Chromium

## Kurulum

Projeyi yerel ortamınızda çalıştırmak için aşağıdaki komutları uygulayın:

```bash
pip install -r requirements.txt
playwright install chromium
```

## Çalıştırma

```bash
python -m streamlit run app.py
```

Komut çalıştırıldıktan sonra Streamlit uygulamasının sunduğu yerel adres üzerinden arayüze erişebilirsiniz.

## Projenin Kapsamı

Çerez İzi, çerez tercihlerinin ardından gözlemlenen veri aktarımını incelemeyi ve bulguları anlaşılır biçimde sunmayı amaçlayan bir bilgisayar mühendisliği bitirme projesidir. Analiz sonuçları, kullanılan ölçüm yöntemleri ve elde edilebilen teknik verilerle sınırlıdır; tespit edilen her ağ isteği tek başına kişisel verilerin toplandığını veya kötüye kullanıldığını kanıtlamaz.

Daha ayrıntılı teknik bilgiler ve geliştirme yönergeleri için `CLAUDE.md` dosyasını inceleyebilirsiniz.
