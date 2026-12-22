from django.urls import path

from . import views

app_name = "recipes"

urlpatterns = [
    path("", views.RecipeListView.as_view(), name="list"),
    path("search/", views.recipe_search, name="search"),
    path("<int:recipe_id>/", views.RecipeDetailView.as_view(), name="detail"),
]
