import azure.functions as func
from django.core.wsgi import get_wsgi_application
import os
import logging

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "project.settings")
application = get_wsgi_application()

logger = logging.getLogger("Azure Functions")


async def main(req: func.HttpRequest) -> func.HttpResponse:
    """Azure Functions HTTP trigger entry point for Django app."""
    logger.info(f"Received {req.method} {req.url}")
    try:
        response = await application(
            req.environ,
            lambda status, headers: None
        )
        return func.HttpResponse(response, status_code=200)
    except Exception as e:
        logger.error(f"Error processing request: {str(e)}")
        return func.HttpResponse(
            "Internal Server Error",
            status_code=500,
        )
