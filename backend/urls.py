from ninja import NinjaAPI
from django.urls import path
from . import views  # or main.py - check your files

router = NinjaAPI()

# Quick login fix
@router.post("/auth/login")
def login(request, data: dict):
    if data.get("username") == "Ossama123" and data.get("password") == "admin":
        return {"token": "jwt-fake-123", "success": True}
    return 401, {"error": "Invalid credentials"}

urlpatterns = [path("auth/", router.urls)]
