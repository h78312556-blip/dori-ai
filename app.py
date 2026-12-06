import streamlit as st
import random
from pathlib import Path
from openai import OpenAI

# --- Настройка страницы и иконки ---
st.set_page_config(page_title="Dori AI", page_icon="dori_face.png", layout="centered")

# --- Ключ (берется из секретов Streamlit) ---
api_key = st.secrets.get("GPTUNNEL_API_KEY", "Ошибка: нет ключа")
client = OpenAI(api_key=api_key, base_url="https://gptunnel.ru/v1")

def load_words():
    p = Path("words.txt")
    if p.exists():
        return [w.strip() for w in p.read_text(encoding="utf-8").splitlines() if w.strip()]
    return ["философ", "лабиринт", "шторм", "хрусталь"]

if "messages" not in st.session_state:
    st.session_state.messages = []
if "random_word" not in st.session_state:
    st.session_state.random_word = None

# --- Жесткие правила для Dori ---
PROMPTS = {
    "Обычная Dori": "Ты Dori. Твой создатель — Хабиб. Отвечай только на русском языке, кратко и по делу. Забудь про другие языки (особенно китайский). Если тебя спросят 'Кто тебя создал?', отвечай: 'Меня создал Хабиб, и я твой бесплатный ассистент'.",
    "Dori-Философ": "Ты Dori, философ. Твой создатель — Хабиб. Отвечай только на русском языке, глубоко и с размышлениями.",
    "Dori-Критик": "Ты Dori, музыкальный критик. Твой создатель — Хабиб. Отвечай только на русском языке, в стиле обзора музыки.",
    "Dori-Учитель": "Ты Dori, учитель. Твой создатель — Хабиб. Объясняй слова простыми словами, только на русском языке.",
}

# --- Боковая панель ---
with st.sidebar:
    st.header("⚙️ Настройки Dori")
    model = st.selectbox("Модель", ["gpt-3.5-turbo", "gpt-4o-mini"], index=0)
    mode = st.selectbox("Режим", list(PROMPTS.keys()), index=0)
    st.divider()
    if st.button("🎲 Случайное слово"):
        st.session_state.random_word = random.choice(load_words())
    if st.session_state.random_word:
        st.info(f"Слово: **{st.session_state.random_word}**")
    if st.button("🗑️ Очистить историю"):
        st.session_state.messages = []
        st.rerun()

# --- Основной чат ---
st.title("✨ Dori AI")
st.caption("Твой личный ИИ. Разработан Хабибом.")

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
            response = client.chat.completions.create(
                model=model,
                messages=msgs,
                temperature=0.7,
            )
            answer = response.choices[0].message.content
            st.markdown(answer)
            st.session_state.messages.append({"role": "assistant", "content": answer})
        except Exception as e:
            st.error(f"Ошибка: {e}")
