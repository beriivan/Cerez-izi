import streamlit as st

st.set_page_config(page_title="Hakkında", page_icon="🍪", layout="wide")

st.title("Çerez İzi Hakkında")
st.caption("Projemiz ve ekibimiz hakkında bilgi edinin")

st.subheader("Proje Amacı")
st.write(
    "Çerez İzi, web sitelerinde çerezlerin kabul edilmesi veya reddedilmesi sonrasında "
    "gerçekleşen veri aktarımını inceleyen, kullanıcıların gizlilik farkındalığını "
    "artırmayı hedefleyen bir analiz platformudur."
)

st.subheader("Nasıl çalışır?")
st.markdown(
    "- Her site üç durumda açılır: izin vermeden, Reddet'ten sonra, Kabul'den sonra.\n"
    "- Her durumda hangi üçüncü taraf alan adlarına istek gittiği kaydedilir.\n"
    "- Alan adları takipçi listesiyle eşleştirilir. Listede olmayanları yapay zeka modeli tahmin eder.\n"
    "- Sonuçlardan her siteye bir gizlilik notu verilir."
)

st.subheader("Ekip")
k1, k2 = st.columns(2)
with k1:
    st.markdown("**Satı Tunceli**")
    st.caption("Ölçüm Motoru")
with k2:
    st.markdown("**Berivan Soruç**")
    st.caption("Analiz ve Araştırma")

st.divider()
st.caption("Düzce Üniversitesi | Bilgisayar Mühendisliği Bitirme Projesi | 2026")
