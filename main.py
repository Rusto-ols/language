import streamlit as st
from lingua import LanguageDetectorBuilder

st.set_page_config(
    page_title="Language Detector",
    page_icon="🌍",
    layout="centered",
)

st.markdown(
    """
    <style>
      .block-container { padding-top: 2rem; padding-bottom: 2rem; max-width: 920px; }
      .big-title { font-size: 2.1rem; font-weight: 800; margin-bottom: 0.2rem; }
      .subtitle { font-size: 1.05rem; opacity: 0.85; margin-bottom: 1.2rem; }
      .card { border: 1px solid rgba(250,250,250,0.12); border-radius: 16px; padding: 16px 18px; background: rgba(255,255,255,0.03); }
      .hint { font-size: 0.9rem; opacity: 0.75; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown('<div class="big-title">🌍 Определение языка текста</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="subtitle">Вставь фразу — и приложение покажет язык (и уверенность).</div>',
    unsafe_allow_html=True,
)


@st.cache_resource
def get_detector():
    return LanguageDetectorBuilder.from_all_languages().build()


detector = get_detector()

with st.container():
    st.markdown('<div class="card">', unsafe_allow_html=True)

    text = st.text_area(
        "Текст для проверки",
        placeholder="Например: Привет! Как дела? / Hello! How are you? / Bonjour !",
        height=160,
    )

    col1, col2, col3 = st.columns([1, 1, 1])
    with col1:
        top_k = st.selectbox("Сколько вариантов показать", [1, 3, 5], index=1)
    with col2:
        min_chars = st.number_input("Мин. букв для проверки", min_value=5, max_value=200, value=20, step=1)
    with col3:
        threshold = st.slider("Порог уверенности", 0.0, 1.0, 0.60, 0.05)

    st.markdown(
        '<div class="hint">💡 Совет: на очень коротких строках детекторы часто ошибаются. Лучше 20–30+ букв.</div>',
        unsafe_allow_html=True)

    detect = st.button("🔎 Определить", use_container_width=True)

    st.markdown("</div>", unsafe_allow_html=True)


def letters_count(s: str) -> int:
    return sum(ch.isalpha() for ch in (s or ""))


if detect:
    if not text.strip():
        st.warning("Вставь текст для проверки.")
    else:
        n_letters = letters_count(text)
        if n_letters < min_chars:
            st.info(
                f"Слишком коротко: букв **{n_letters}**, нужно хотя бы **{min_chars}**. Добавь ещё немного текста 🙂")
        else:
            confs = detector.compute_language_confidence_values(text)
            confs = sorted(confs, key=lambda x: x.value, reverse=True)

            best = confs[0]
            best_name = str(best.language).replace("Language.", "").replace("_", " ").title()
            best_score = float(best.value)

            left, right = st.columns([1, 1])
            with left:
                st.metric("Лучший вариант", best_name)
            with right:
                st.metric("Уверенность", f"{best_score:.2f}")

            if best_score < threshold:
                st.warning("Я не очень уверен 🤔 Попробуй добавить больше текста или проверь топ вариантов ниже.")

            st.divider()

            st.subheader(f"Топ-{top_k} вариантов")
            for item in confs[:top_k]:
                name = str(item.language).replace("Language.", "").replace("_", " ").title()
                score = float(item.value)
                st.write(f"**{name}**")
                st.progress(min(max(score, 0.0), 1.0))
                st.caption(f"{score:.3f}")

            st.divider()
            with st.expander("Показать технические детали"):
                st.json(
                    {
                        "letters_count": n_letters,
                        "top": [
                            {"language": str(x.language), "confidence": float(x.value)}
                            for x in confs[:top_k]
                        ],
                    }
                )
