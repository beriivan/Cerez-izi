import streamlit as st

st.set_page_config(page_title="Gizlilik Rehberi", page_icon="🛡️", layout="wide")

st.title("Dijital Dünyada Daha Güvenli Olun")
st.caption("Çerezler, takipçiler ve gizlilik riskleri hakkında bilmeniz gerekenler")

with st.expander("Çerez nedir?", expanded=True):
    st.write(
        "Çerezler, ziyaret ettiğiniz web sitelerinin cihazınızda sakladığı küçük veri dosyalarıdır. "
        "Oturumunuzu açık tutmak, tercihlerinizi hatırlamak ve siteyi daha iyi çalıştırmak için kullanılır. "
        "Bazı çerezler ise sitenin kendisine değil, reklam ve analiz şirketlerine aittir."
    )

with st.expander("Takipçiler neden tehlikeli?"):
    st.write(
        "Takipçiler, hangi sitelere girdiğinizi ve neler yaptığınızı farklı sitelerde birleştirip "
        "sizin hakkınızda bir profil çıkarabilir. Bu bilgi çoğunlukla reklam için kullanılır. "
        "Sorun, bunun genellikle sizin net olarak bilmeden ve isteyerek karar vermeden olmasıdır."
    )
    st.write(
        "Bu projede takipçi: ölçümde Reklam veya İstatistik kategorisinde "
        "olan üçüncü taraf alan adlarıdır."
    )

with st.expander("TCF nedir?"):
    st.write(
        "TCF (Transparency and Consent Framework), reklam sektörünün çerez izni için kullandığı ortak "
        "bir standarttır. TCF kullanan siteler, hangi amaçlar için hangi şirketlere izin "
        "verdiğinizi makinelerin okuyabileceği biçimde saklar. Çerez İzi bu bilgiyi okuyabildiği "
        "sitelerde gösterir."
    )

with st.expander("Gizlilik puanı nasıl hesaplanır?"):
    st.write("Her siteye A'dan E'ye bir not verilir. Kurallar şöyledir:")
    st.markdown(
        "- Siz izin vermeden takipçi çalışıyorsa: **E**\n"
        "- Reddet'e bastıktan sonra da takipçi çalışıyorsa: en fazla **D**\n"
        "- Parmak izi alan script varsa: notu bir harf düşer\n"
        "- İlk ekranda Reddet düğmesi yoksa: notu bir harf düşer\n"
        "- Hiçbiri yoksa: **A**"
    )
    st.caption(
        "Takipçi sayıları en az değerdir. Listede olmayan bir takipçi sayılmamış olabilir."
    )

with st.expander("Kendinizi nasıl korursunuz?"):
    st.markdown(
        "- Çerez penceresinde mümkünse **Reddet**'i seçin.\n"
        "- Tarayıcınızda üçüncü taraf çerezlerini engelleyin.\n"
        "- Reklam ve izleyici engelleyen bir eklenti kullanın.\n"
        "- Tarayıcı çerezlerini düzenli olarak temizleyin.\n"
        "- Daha şeffaf siteleri tercih edin."
    )
