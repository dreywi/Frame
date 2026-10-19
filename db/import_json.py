"""Перенос данных из JSON-файлов в базу SQLite."""

import json
import sqlite3
from pathlib import Path
from typing import Any

from db.database import get_connection

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
USERS_FILE = DATA_DIR / "users.json"
RECIPES_FILE = DATA_DIR / "recipes.json"
REVIEWS_FILE = DATA_DIR / "reviews.json"


def load_json(path: Path) -> Any:
    with open(path, encoding="utf-8") as file:
        return json.load(file)


def clear_tables(conn: sqlite3.Connection) -> None:
    """Очистить таблицы, чтобы импорт можно было выполнить повторно."""
    conn.executescript(
        """
        DELETE FROM reviews;
        DELETE FROM ingredients;
        DELETE FROM recipes;
        DELETE FROM users;
        """
    )


def import_users(conn: sqlite3.Connection) -> None:
    conn.executemany(
        "INSERT INTO users (id, name, email) VALUES (?, ?, ?)",
        [
            (user["id"], user["name"], user["email"])
            for user in load_json(USERS_FILE)
        ],
    )


def import_recipes(conn: sqlite3.Connection) -> None:
    recipes = load_json(RECIPES_FILE)
    conn.executemany(
        """
        INSERT INTO recipes (
            id, title, category, servings, cook_time_min,
            calories_per_serving
        )
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        [
            (
                recipe["id"],
                recipe["title"],
                recipe["category"],
                recipe["servings"],
                recipe["cook_time_min"],
                recipe["calories_per_serving"],
            )
            for recipe in recipes
        ],
    )
    conn.executemany(
        """
        INSERT INTO ingredients (recipe_id, name, amount, unit)
        VALUES (?, ?, ?, ?)
        """,
        [
            (recipe["id"], item["name"], item["amount"], item["unit"])
            for recipe in recipes
            for item in recipe.get("ingredients", [])
        ],
    )


def import_reviews(conn: sqlite3.Connection) -> None:
    conn.executemany(
        """
        INSERT INTO reviews (
            id, recipe_id, user_id, rating, comment, is_deleted
        )
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        [
            (
                review["id"],
                review["recipe_id"],
                review["user_id"],
                review["rating"],
                review.get("comment") or None,
                int(review.get("is_deleted", False)),
            )
            for review in load_json(REVIEWS_FILE)
        ],
    )


def main() -> None:
    conn = get_connection()
    try:
        clear_tables(conn)
        import_users(conn)
        import_recipes(conn)
        import_reviews(conn)
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    main()
