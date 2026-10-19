"""Подключение к базе данных SQLite."""

import sqlite3
from pathlib import Path
from typing import List, Sequence

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "recipes.sqlite"


def get_connection() -> sqlite3.Connection:
    """Открыть соединение с включенной проверкой внешних ключей."""
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def fetch_all(sql: str, params: Sequence = ()) -> List[sqlite3.Row]:
    """Выполнить запрос и вернуть строки с доступом к полям по имени."""
    conn = get_connection()
    conn.row_factory = sqlite3.Row
    try:
        return conn.execute(sql, params).fetchall()
    finally:
        conn.close()
