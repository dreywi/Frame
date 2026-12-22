from django.urls import path

from . import views

app_name = "reviews"

urlpatterns = [
    path("", views.ReviewListView.as_view(), name="list"),
    path("statistics/", views.statistics, name="statistics"),
    path("<int:review_id>/", views.ReviewDetailView.as_view(), name="detail"),
]
