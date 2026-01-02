import logging
from functools import lru_cache
from typing import Dict, Any

logger = logging.getLogger(__name__)


@lru_cache(maxsize=1)
def get_deployment_config() -> Dict[str, Any]:
    """Load deployment configuration from environment."""
    import os
    from django.conf import settings

    return {
        "azure_openai_endpoint": settings.AZURE_OPENAI_ENDPOINT,
        "azure_search_endpoint": settings.AZURE_SEARCH_ENDPOINT,
        "cosmos_endpoint": settings.AZURE_COSMOS_ENDPOINT,
        "debug_mode": settings.DEBUG,
    }


def log_request(method: str, path: str, status_code: int, **kwargs: Any) -> None:
    """Structured logging for requests."""
    logger.info(
        "request_completed",
        extra={
            "method": method,
            "path": path,
            "status_code": status_code,
            **kwargs,
        },
    )


def log_error(error_msg: str, exception: Exception, **kwargs: Any) -> None:
    """Structured logging for errors."""
    logger.error(
        error_msg,
        exc_info=True,
        extra={
            "exception_type": type(exception).__name__,
            **kwargs,
        },
    )
