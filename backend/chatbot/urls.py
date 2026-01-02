from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import TeamViewSet, MatchViewSet, SentimentView, ChatView, health

router = DefaultRouter()
router.register(r"teams", TeamViewSet, basename="team")
router.register(r"matches", MatchViewSet, basename="match")

urlpatterns = [
    path("", include(router.urls)),
    path("chat/", ChatView.as_view(), name="chat"),
    path("health/", health, name="health"),
    path("sentiment/", SentimentView.as_view(), name="sentiment"),
]
