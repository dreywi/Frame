
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render
from django.views.generic import DetailView, ListView

from db.database import fetch_all
from mixins import DataMixin


class RecipeListView(DataMixin, ListView):
    title_page = "Все рецепты"
    template_name = "recipes/recipe_list.html"
    context_object_name = "recipes"
    paginate_by = 2

    def get_queryset(self):
        return fetch_all(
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

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["total_recipes"] = fetch_all(
            "SELECT COUNT(*) AS total FROM recipes"
        )[0]["total"]
        return context


class RecipeDetailView(DataMixin, DetailView):
    title_page = "Информация о рецепте"
    template_name = "recipes/recipe_detail.html"
    context_object_name = "recipe"
    pk_url_kwarg = "recipe_id"

    def get_object(self, queryset=None):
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
            [self.kwargs["recipe_id"]],
        )
        return rows[0] if rows else None

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        recipe_id = self.kwargs["recipe_id"]

        context["ingredients"] = fetch_all(
            """
            SELECT name, amount, unit
            FROM ingredients
            WHERE recipe_id = ?
            ORDER BY id
            """,
            [recipe_id],
        )

        context["rating"] = fetch_all(
            """
            SELECT ROUND(AVG(rating), 1) AS rating
            FROM reviews
            WHERE recipe_id = ?
              AND is_deleted = 0
            """,
            [recipe_id],
        )[0]["rating"]

        return context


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
