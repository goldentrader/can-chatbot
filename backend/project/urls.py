from django.contrib import admin
from django.urls import include, path
from rest_framework import routers
from drf_spectacular.views import SpectacularAPIView, SpectacularRedocView, SpectacularSwaggerView
from chatbot import urls as chatbot_urls
from chatbot.auth_views import register, login, logout, refresh_token, user_profile, update_profile

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include(chatbot_urls)),
    # Authentication endpoints
    path("api/auth/register/", register, name="register"),
    path("api/auth/login/", login, name="login"),
    path("api/auth/logout/", logout, name="logout"),
    path("api/auth/refresh/", refresh_token, name="refresh_token"),
    path("api/auth/profile/", user_profile, name="user_profile"),
    path("api/auth/profile/update/", update_profile, name="update_profile"),
    # API docs
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path("api/redoc/", SpectacularRedocView.as_view(url_name="schema"), name="redoc"),
]
