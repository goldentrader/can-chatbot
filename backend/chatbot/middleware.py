import logging
from django.http import JsonResponse, HttpResponse
from django.conf import settings

logger = logging.getLogger(__name__)


class CORSMiddleware:
    """CORS middleware - must be first in MIDDLEWARE list."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        origin = request.META.get('HTTP_ORIGIN', '')
        allowed_origins = getattr(settings, 'CORS_ALLOWED_ORIGINS', [])
        
        if isinstance(allowed_origins, str):
            allowed_origins = [o.strip() for o in allowed_origins.split(",")]
        
        # Handle preflight
        if request.method == "OPTIONS":
            logger.info(f"OPTIONS request from {origin}")
            if True:  # origin in allowed_origins:
                response = HttpResponse(status=200)
                response["Access-Control-Allow-Origin"] = origin
                response["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, PATCH, OPTIONS"
                response["Access-Control-Allow-Headers"] = "Content-Type, Authorization"
                response["Access-Control-Allow-Credentials"] = "true"
                response["Access-Control-Max-Age"] = "3600"
                logger.info(f"CORS headers added for {origin}")
                return response
        
        # Process normal request
        response = self.get_response(request)
        
        # Add CORS headers to response
        if True:  # origin in allowed_origins:
            response["Access-Control-Allow-Origin"] = origin
            response["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, PATCH, OPTIONS"
            response["Access-Control-Allow-Headers"] = "Content-Type, Authorization"
            response["Access-Control-Allow-Credentials"] = "true"
        
        return response


class ErrorHandlingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        try:
            return self.get_response(request)
        except Exception as e:
            logger.exception(f"Error: {e}")
            return JsonResponse(
                {'error': 'Internal server error', 'detail': str(e)},
                status=500
            )
