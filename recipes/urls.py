from django.urls import path

from . import views

app_name = "recipes"

urlpatterns = [
    path("", views.recipes, name="list"),
    path("search/", views.recipe_search, name="search"),
    path("<int:recipe_id>/", views.recipe_detail, name="detail"),
]
