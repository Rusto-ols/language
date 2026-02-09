import streamlit as st
from lingua import LanguageDetectorBuilder

# ---------- Page ----------
st.set_page_config(page_title="Language Detector", page_icon="🌍", layout="centered")

st.markdown(
    """
    <style>
      .block-container { padding-top: 2rem; padding-bottom: 2rem; max-width: 980px; }
      .big-title { font-size: 2.2rem; font-weight: 900; margin-bottom: 0.2rem; }
      .subtitle { font-size: 1.05rem; opacity: 0.85; margin-bottom: 1.2rem; }
      .card { border: 1px solid rgba(250,250,250,0.10); border-radius: 18px; padding: 18px 18px; background: rgba(255,255,255,0.03); }
      .hint { font-size: 0.9rem; opacity: 0.75; }
      .small { font-size: 0.9rem; opacity: 0.8; }
      div[data-testid="stMetricValue"] { font-size: 2.2rem; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown('<div class="big-title">🌍 Определение языка текста</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="subtitle">Вставь фразу — и приложение покажет язык и уверенность (топ вариантов).</div>',
    unsafe_allow_html=True,
)

# ---------- Detector (cached) ----------
@st.cache_resource
def get_detector():
    return LanguageDetectorBuilder.from_all_languages().build()

detector = get_detector()

# ---------- Sidebar controls ----------
st.sidebar.header("⚙️ Настройки")
top_k = st.sidebar.selectbox("Сколько вариантов показать", [1, 3, 5], index=1)
min_chars = st.sidebar.number_input("Мин. букв для проверки", min_value=5, max_value=200, value=20, step=1)
threshold = st.sidebar.slider("Порог уверенности", 0.0, 1.0, 0.60, 0.05)
show_tech = st.sidebar.checkbox("Показывать тех. детали", value=False)

st.sidebar.divider()
st.sidebar.caption("💡 Для коротких строк точность падает. Лучше 20–30+ букв.")

# ---------- Helpers ----------
def letters_count(s: str) -> int:
    return sum(ch.isalpha() for ch in (s or ""))

def pretty_lang_name(lang_obj) -> str:
    return str(lang_obj).replace("Language.", "").replace("_", " ").title()

# ---------- Main card ----------
st.markdown('<div class="card">', unsafe_allow_html=True)

with st.form("detect_form"):
    text = st.text_area(
        "Текст",
        placeholder="Например: Привет! Как дела? / Hello! How are you? / Bonjour !",
        height=170,
        label_visibility="collapsed",
    )
    detect = st.form_submit_button("🔎 Определить язык", use_container_width=True)

st.markdown("</div>", unsafe_allow_html=True)

# ---------- Detection ----------
if detect:
    if not text.strip():
        st.warning("Вставь текст для проверки.")
    else:
        n_letters = letters_count(text)
        if n_letters < min_chars:
            st.info(f"Слишком коротко: букв **{n_letters}**, нужно хотя бы **{min_chars}** 🙂")
        else:
            with st.spinner("Определяю язык..."):
                confs = detector.compute_language_confidence_values(text)

            confs = sorted(confs, key=lambda x: x.value, reverse=True)
            best = confs[0]

            best_name = pretty_lang_name(best.language)
            best_score = float(best.value)

            m1, m2, m3 = st.columns([1, 1, 1])
            m1.metric("Лучший вариант", best_name)
            m2.metric("Уверенность", f"{best_score:.2f}")
            m3.metric("Букв", f"{n_letters}")

            if best_score < threshold:
                st.warning("Я не очень уверен 🤔 Попробуй добавить больше текста или проверь топ вариантов ниже.")
            else:
                st.success("я уверен ✅")

            st.divider()
            st.subheader(f"Топ-{top_k} вариантов")

            for item in confs[:top_k]:
                name = pretty_lang_name(item.language)
                score = float(item.value)
                st.write(f"**{name}**")
                st.progress(min(max(score, 0.0), 1.0))
                st.caption(f"{score:.3f}")

            if show_tech:
                st.divider()
                with st.expander("Технические детали"):
                    st.json(
                        {
                            "letters_count": n_letters,
                            "top": [
                                {"language": str(x.language), "confidence": float(x.value)}
                                for x in confs[:top_k]
                            ],
                        }
                    )
