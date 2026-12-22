
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render
from django.views.generic import DetailView, ListView

from db.database import fetch_all
from mixins import DataMixin


class ReviewListView(DataMixin, ListView):
    title_page = "Все отзывы"
    template_name = "reviews/review_list.html"
    context_object_name = "reviews"
    paginate_by = 2

    def get_queryset(self):
        return fetch_all(
            """
            SELECT
                reviews.id,
                reviews.rating,
                reviews.is_deleted,
                recipes.title AS recipe_title,
                users.name AS user_name
            FROM reviews
            JOIN recipes ON reviews.recipe_id = recipes.id
            JOIN users ON reviews.user_id = users.id
            ORDER BY reviews.id
            """
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["total_reviews"] = fetch_all(
            "SELECT COUNT(*) AS total FROM reviews"
        )[0]["total"]
        return context


class ReviewDetailView(DataMixin, DetailView):
    title_page = "Информация об отзыве"
    template_name = "reviews/review_detail.html"
    context_object_name = "review"
    pk_url_kwarg = "review_id"

    def get_object(self, queryset=None):
        rows = fetch_all(
            """
            SELECT
                reviews.id,
                reviews.rating,
                reviews.comment,
                reviews.is_deleted,
                recipes.id AS recipe_id,
                recipes.title AS recipe_title,
                users.name AS user_name,
                users.email AS user_email
            FROM reviews
            JOIN recipes ON reviews.recipe_id = recipes.id
            JOIN users ON reviews.user_id = users.id
            WHERE reviews.id = ?
            """,
            [self.kwargs["review_id"]],
        )
        return rows[0] if rows else None


def statistics(request: HttpRequest) -> HttpResponse:
    totals = fetch_all(
        """
        SELECT
            (SELECT COUNT(*) FROM recipes) AS recipes_count,
            (SELECT COUNT(*) FROM users) AS users_count,
            (SELECT COUNT(*) FROM reviews) AS reviews_count,
            (SELECT COUNT(*) FROM reviews WHERE is_deleted = 0)
                AS active_reviews_count
        """
    )[0]

    by_recipe = fetch_all(
        """
        SELECT
            recipes.id,
            recipes.title,
            COUNT(reviews.id) AS reviews_count,
            ROUND(AVG(reviews.rating), 1) AS avg_rating
        FROM recipes
        LEFT JOIN reviews
            ON reviews.recipe_id = recipes.id
            AND reviews.is_deleted = 0
        GROUP BY recipes.id, recipes.title
        ORDER BY reviews_count DESC, recipes.title
        """
    )

    by_category = fetch_all(
        """
        SELECT
            category,
            COUNT(*) AS recipes_count,
            ROUND(AVG(cook_time_min)) AS avg_cook_time
        FROM recipes
        GROUP BY category
        ORDER BY recipes_count DESC, category
        """
    )

    min_rating = 4

    top_rated = fetch_all(
        """
        SELECT
            recipes.id,
            recipes.title,
            ROUND(AVG(reviews.rating), 1) AS avg_rating
        FROM recipes
        JOIN reviews ON reviews.recipe_id = recipes.id
        WHERE reviews.is_deleted = 0
        GROUP BY recipes.id, recipes.title
        HAVING AVG(reviews.rating) >= ?
        ORDER BY avg_rating DESC
        """,
        [min_rating],
    )

    context = {
        "totals": totals,
        "by_recipe": by_recipe,
        "by_category": by_category,
        "top_rated": top_rated,
        "min_rating": min_rating,
    }

    return render(request, "reviews/statistics.html", context)
