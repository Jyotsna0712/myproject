from django.urls import path

from .views import (
    ProductSearchAPIView,
    RecentSearchesAPIView,
    home_redirect,
    login_view,
    logout_view,
    register_view,
    search_view,
)

app_name = "comparator"

urlpatterns = [
    path("", home_redirect, name="home"),
    path("login/", login_view, name="login"),
    path("register/", register_view, name="register"),
    path("logout/", logout_view, name="logout"),
    path("search/", search_view, name="search"),
    path("api/search/", ProductSearchAPIView.as_view(), name="api-search"),
    path("api/recent-searches/", RecentSearchesAPIView.as_view(), name="api-recent-searches"),
]
