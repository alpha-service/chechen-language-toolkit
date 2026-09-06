"""
Скачивает датасет NM-development/nmd-ce-ru-171k-v0 с HuggingFace
и сохраняет его в локальную SQLite базу для использования в словаре.

Запуск:
    python build_dictionary.py
"""

import sqlite3
from pathlib import Path

from datasets import load_dataset

DB_PATH = Path("dictionary.db")


def main() -> None:
    print("Скачиваю датасет с HuggingFace (NM-development/nmd-ce-ru-171k-v0)...")
    ds = load_dataset("NM-development/nmd-ce-ru-171k-v0")

    # Покажем какие сплиты и колонки реально есть в датасете
    split_name = list(ds.keys())[0]
    print(f"Найден сплит: {split_name}")
    print(f"Колонки: {ds[split_name].column_names}")
    print(f"Всего строк: {len(ds[split_name])}")

    # Удаляем старую базу, если есть, и создаём заново
    if DB_PATH.exists():
        DB_PATH.unlink()

    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        """
        CREATE TABLE words (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            chechen TEXT NOT NULL,
            russian TEXT NOT NULL,
            word_count INTEGER NOT NULL
        )
        """
    )
    # Индексы для быстрого поиска в обе стороны
    conn.execute("CREATE INDEX idx_chechen ON words(chechen)")
    conn.execute("CREATE INDEX idx_russian ON words(russian)")

    # Определяем реальные имена колонок (обычно 'ce' и 'ru', но подстрахуемся)
    columns = ds[split_name].column_names
    ce_col = next((c for c in columns if c.lower() in ("ce", "chechen", "che")), columns[0])
    ru_col = next((c for c in columns if c.lower() in ("ru", "russian", "rus")), columns[1])
    print(f"Использую колонки: chechen='{ce_col}', russian='{ru_col}'")

    rows = []
    for row in ds[split_name]:
        ce_text = (row[ce_col] or "").strip()
        ru_text = (row[ru_col] or "").strip()
        if not ce_text or not ru_text:
            continue
        word_count = len(ce_text.split())
        rows.append((ce_text, ru_text, word_count))

    conn.executemany(
        "INSERT INTO words (chechen, russian, word_count) VALUES (?, ?, ?)",
        rows,
    )
    conn.commit()

    total = conn.execute("SELECT COUNT(*) FROM words").fetchone()[0]
    words_only = conn.execute("SELECT COUNT(*) FROM words WHERE word_count <= 2").fetchone()[0]
    phrases = conn.execute(
        "SELECT COUNT(*) FROM words WHERE word_count BETWEEN 3 AND 5"
    ).fetchone()[0]
    sentences = conn.execute("SELECT COUNT(*) FROM words WHERE word_count > 5").fetchone()[0]

    print()
    print(f"Готово! База сохранена в {DB_PATH.resolve()}")
    print(f"  Всего пар: {total}")
    print(f"    - слова (1-2 слова):     {words_only}")
    print(f"    - фразы (3-5 слов):      {phrases}")
    print(f"    - предложения (6+ слов): {sentences}")

    conn.close()


if __name__ == "__main__":
    main()
