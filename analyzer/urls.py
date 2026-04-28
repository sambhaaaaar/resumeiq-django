from django.urls import path
from . import views

urlpatterns = [
    path("", views.landing_page, name="landing"),
    path("analyzer/", views.home, name="home"),
    path("history/", views.history, name="history"),
]
