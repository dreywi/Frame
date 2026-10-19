from django.http import HttpRequest, HttpResponse
from django.shortcuts import render

from db.database import fetch_all


def recipes(request: HttpRequest) -> HttpResponse:
    recipes_list = fetch_all(
        """
        SELECT
            id,
            title,
            category,
            cook_time_min,
            CASE
                WHEN cook_time_min <= 15 THEN 'быстрый'
                WHEN cook_time_min <= 40 THEN 'средний'
                ELSE 'долгий'
            END AS speed_label
        FROM recipes
        ORDER BY title
        """
    )
    context = {
        "recipes": recipes_list,
    }
    return render(request, "recipes/recipe_list.html", context)


def recipe_detail(request: HttpRequest, recipe_id: int) -> HttpResponse:
    rows = fetch_all(
        """
        SELECT
            id,
            title,
            category,
            servings,
            cook_time_min,
            calories_per_serving,
            CASE
                WHEN cook_time_min <= 15 THEN 'быстрый'
                WHEN cook_time_min <= 40 THEN 'средний'
                ELSE 'долгий'
            END AS speed_label
        FROM recipes
        WHERE id = ?
        """,
        [recipe_id],
    )
    recipe = rows[0] if rows else None
    ingredients = []
    rating = None
    if recipe is not None:
        ingredients = fetch_all(
            """
            SELECT name, amount, unit
            FROM ingredients
            WHERE recipe_id = ?
            ORDER BY id
            """,
            [recipe_id],
        )
        rating = fetch_all(
            """
            SELECT ROUND(AVG(rating), 1) AS rating
            FROM reviews
            WHERE recipe_id = ?
              AND is_deleted = 0
            """,
            [recipe_id],
        )[0]["rating"]
    context = {
        "recipe": recipe,
        "ingredients": ingredients,
        "rating": rating,
    }
    return render(
        request,
        "recipes/recipe_detail.html",
        context,
        status=404 if recipe is None else 200,
    )


def recipe_search(request: HttpRequest) -> HttpResponse:
    categories = fetch_all(
        """
        SELECT DISTINCT category
        FROM recipes
        ORDER BY category
        """
    )
    max_time = request.GET.get("max_time", "")
    category = request.GET.get("category", "")
    results = []
    error = ""
    if max_time:
        if max_time.isdigit():
            results = fetch_all(
                """
                SELECT id, title, category, cook_time_min
                FROM recipes
                WHERE cook_time_min <= ?
                  AND (? = '' OR category = ?)
                ORDER BY cook_time_min, title
                """,
                [int(max_time), category, category],
            )
        else:
            error = "Время нужно указать целым числом минут."
    context = {
        "categories": categories,
        "max_time": max_time,
        "category": category,
        "results": results,
        "error": error,
    }
    return render(request, "recipes/recipe_search.html", context)
