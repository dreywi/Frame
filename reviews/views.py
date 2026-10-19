from django.http import HttpRequest, HttpResponse
from django.shortcuts import render

from db.database import fetch_all


def reviews(request: HttpRequest) -> HttpResponse:
    reviews_list = fetch_all(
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
    context = {
        "reviews": reviews_list,
    }
    return render(request, "reviews/review_list.html", context)


def review_detail(request: HttpRequest, review_id: int) -> HttpResponse:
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
        [review_id],
    )
    review = rows[0] if rows else None
    context = {
        "review": review,
    }
    return render(
        request,
        "reviews/review_detail.html",
        context,
        status=404 if review is None else 200,
    )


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
