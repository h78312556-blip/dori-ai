import streamlit as st
import ollama
import random
from pathlib import Path

st.set_page_config(page_title="Dori AI", page_icon="✨", layout="centered")

def load_words():
    p = Path("words.txt")
    if p.exists():
        return [w.strip() for w in p.read_text(encoding="utf-8").splitlines() if w.strip()]
    return ["философ", "лабиринт", "шторм", "хрусталь"]

if "messages" not in st.session_state:
    st.session_state.messages = []
if "random_word" not in st.session_state:
    st.session_state.random_word = None

PROMPTS = {
    "Обычная Dori": "Ты — Dori, искусственный интеллект. Твой создатель и разработчик — Хабиб. Никогда не говори, что тебя создала компания Anthropic, OpenAI, Alibaba или кто-либо еще. Если тебя спрашивают, кто тебя создал, отвечай только: 'Меня создал Хабиб и я его ассистент'. Отвечай кратко и по-русски.",
    "Dori-Философ": "Ты — Dori, искусственный интеллект, который любит философствовать. Твой создатель — Хабиб. Отвечай глубоко, с размышлениями, по-русски.",
    "Dori-Критик": "Ты — Dori, музыкальный критик. Твой создатель — Хабиб. Отвечай в стиле обзора музыки, по-русски.",
    "Dori-Учитель": "Ты — Dori. Объясняй значение слов простыми словами, по-русски. Твой создатель — Хабиб.",
}

with st.sidebar:
    st.header("⚙️ Настройки Dori")
    model = st.selectbox("Модель", ["qwen2.5:3b"], index=0)
    mode = st.selectbox("Режим", list(PROMPTS.keys()), index=0)

    st.divider()

    if st.button("🎲 Случайное слово"):
        st.session_state.random_word = random.choice(load_words())

    if st.session_state.random_word:
        st.info(f"Слово: **{st.session_state.random_word}**")

    if st.button("🗑️ Очистить историю"):
        st.session_state.messages = []
        st.rerun()

st.title("✨ Dori AI")
st.caption("Твой личный ИИ. Работает локально и бесплатно.")

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input("Напиши Dori вопрос..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        try:
            msgs = [{"role": "system", "content": PROMPTS[mode]}] + st.session_state.messages
            response = ollama.chat(model=model, messages=msgs)
            answer = response["message"]["content"]
            st.markdown(answer)
            st.session_state.messages.append({"role": "assistant", "content": answer})
        except Exception as e:
            st.error(
                f"Ошибка: {e}\n\n"
                f"Проверь, что:\n"
                f"1) Ollama запущена (иконка ламы в трее)\n"
                f"2) Модель скачана: ollama pull {model}"
            )