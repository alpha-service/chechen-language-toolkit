"""
UchiChechen — прототип веб-интерфейса на Gradio (v2).

Объединяет:
  1. Переводчик (Google Translate, через nohcho)
  2. Словарь (поиск по dictionary.db, датасет Мациева) — клик по строке озвучивает слово
  3. Озвучка (MMS-TTS, через nohcho)

Запуск:
    python app.py

Откроется на http://localhost:7860
"""

import sqlite3
from pathlib import Path

import gradio as gr
import pandas as pd

from nohcho.translate.registry import get_translator
from nohcho.tts.registry import get_synthesizer
from nohcho.languages import resolve

DB_PATH = Path("dictionary.db")

# --- Ленивая инициализация движков (чтобы сайт стартовал быстро) ---
_translator = None
_synthesizer = None


def get_translator_cached():
    global _translator
    if _translator is None:
        _translator = get_translator("google")
    return _translator


def get_synthesizer_cached():
    global _synthesizer
    if _synthesizer is None:
        _synthesizer = get_synthesizer("mms")
    return _synthesizer


# --- 1. Переводчик ---

def translate_text(text: str, direction: str) -> str:
    if not text.strip():
        return ""
    engine = get_translator_cached()
    if direction == "Русский → Чеченский":
        src, tgt = resolve("rus"), resolve("che")
    else:
        src, tgt = resolve("che"), resolve("rus")
    result = engine.translate(text, src, tgt)
    return result.text


# --- 2. Словарь ---

def search_dictionary(query: str) -> pd.DataFrame:
    if not query.strip():
        return pd.DataFrame(columns=["Чеченский", "Русский"])
    conn = sqlite3.connect(DB_PATH)
    rows = conn.execute(
        """
        SELECT chechen, russian FROM words
        WHERE chechen LIKE ? OR russian LIKE ?
        ORDER BY word_count ASC
        LIMIT 30
        """,
        (f"%{query}%", f"%{query}%"),
    ).fetchall()
    conn.close()
    return pd.DataFrame(rows, columns=["Чеченский", "Русский"])


def on_row_select(df: pd.DataFrame, evt: gr.SelectData):
    """Срабатывает когда пользователь кликает на строку в таблице результатов."""
    if df is None or len(df) == 0:
        return None, ""
    row_index = evt.index[0]
    chechen_word = df.iloc[row_index]["Чеченский"]
    audio_path = speak_text(chechen_word)
    return audio_path, chechen_word


# --- 3. Озвучка (общая функция, используется и в словаре, и на отдельной вкладке) ---

def speak_text(text: str) -> str:
    if not text or not text.strip():
        return None
    engine = get_synthesizer_cached()
    lang = resolve("che")
    result = engine.synthesize(text, lang)
    out_path = "tts_output.wav"
    result.save(out_path)
    return out_path


# --- Интерфейс ---

with gr.Blocks(title="UchiChechen — Нохчийн мотт") as demo:
    gr.Markdown("# Нохчийн мотт — UchiChechen\nБесплатная платформа для изучения чеченского языка")

    with gr.Tab("Переводчик"):
        with gr.Row():
            with gr.Column():
                direction = gr.Radio(
                    ["Русский → Чеченский", "Чеченский → Русский"],
                    value="Русский → Чеченский",
                    label="Направление",
                )
                input_text = gr.Textbox(label="Текст", lines=3, placeholder="Введите текст...")
                translate_btn = gr.Button("Перевести", variant="primary")
            with gr.Column():
                output_text = gr.Textbox(label="Перевод", lines=3)
                speak_translation_btn = gr.Button("🔊 Озвучить перевод")
                translation_audio = gr.Audio(label="Озвучка")

        translate_btn.click(translate_text, [input_text, direction], output_text)
        speak_translation_btn.click(speak_text, output_text, translation_audio)

    with gr.Tab("Словарь"):
        gr.Markdown(
            "Поиск по словарю Мациева (171 204 пары, чеченский-русский). "
            "**Нажмите на строку в результатах, чтобы услышать произношение.**"
        )
        search_box = gr.Textbox(label="Поиск", placeholder="Введите слово на русском или чеченском...")
        results_table = gr.Dataframe(
            headers=["Чеченский", "Русский"],
            label="Результаты (кликните на строку для озвучки)",
            interactive=False,
        )
        with gr.Row():
            selected_word = gr.Textbox(label="Выбранное слово", interactive=False)
            dict_audio = gr.Audio(label="Произношение")

        search_box.change(search_dictionary, search_box, results_table)
        results_table.select(on_row_select, results_table, [dict_audio, selected_word])

    with gr.Tab("Озвучка"):
        gr.Markdown("Синтез речи на чеченском языке (Meta MMS)")
        speak_input = gr.Textbox(label="Текст на чеченском", lines=3)
        speak_btn = gr.Button("🔊 Озвучить", variant="primary")
        speak_audio = gr.Audio(label="Результат")
        speak_btn.click(speak_text, speak_input, speak_audio)


if __name__ == "__main__":
    demo.launch()
