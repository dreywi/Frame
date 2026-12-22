
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render
from django.views.generic import TemplateView

from mixins import DataMixin


class HomePageView(DataMixin, TemplateView):
    title_page = "Главная страница"
    template_name = "homepage/index.html"


def page_not_found(
    request: HttpRequest,
    exception: Exception
) -> HttpResponse:
    return render(request, "homepage/page_not_found.html", status=404)
