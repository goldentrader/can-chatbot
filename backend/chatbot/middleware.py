import logging
import json
from django.http import JsonResponse
from django.conf import settings
from django.utils.deprecation import MiddlewareMixin

logger = logging.getLogger(__name__)


class CORSMiddleware(MiddlewareMixin):
    """Simple CORS middleware for development and Azure deployment."""

    def process_response(self, request, response):
        origin = request.META.get("HTTP_ORIGIN", "")
        allowed_origins = settings.CORS_ALLOWED_ORIGINS
        if isinstance(allowed_origins, str):
            allowed_origins = [o.strip() for o in allowed_origins.split(",")]
        if origin in allowed_origins or "*" in allowed_origins:
            response["Access-Control-Allow-Origin"] = origin or "*"
            response["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS"
            response["Access-Control-Allow-Headers"] = "Content-Type, Authorization"
        return response


class ErrorHandlingMiddleware(MiddlewareMixin):
    """Global error handling and logging middleware."""

    def process_exception(self, request, exception):
        logger.exception(f"Unhandled exception on {request.method} {request.path}")
        return JsonResponse(
            {
                "error": "Internal server error",
                "detail": str(exception) if settings.DEBUG else "An error occurred",
            },
            status=500,
        )
