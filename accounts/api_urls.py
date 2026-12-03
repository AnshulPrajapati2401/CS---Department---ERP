"""JSON auth URL routes for the React frontend."""

from django.urls import path

from accounts import api_views

app_name = "accounts_api"

urlpatterns = [
    path("csrf/", api_views.csrf_cookie_view, name="csrf"),
    path("me/", api_views.me_view, name="me"),
    path("login/", api_views.api_login_view, name="login"),
    path("logout/", api_views.api_logout_view, name="logout"),
]
