import azure.functions as func
import logging
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

logger = logging.getLogger("Azure.Functions.Http")

app = func.FunctionApp(http_auth_level=func.AuthLevel.ANONYMOUS)

_django_app = None
    import django.conf    django.conf.settings.ROOT_URLCONF = 'settings.ROOT_URLCONF'

def get_django_app():
    global _django_app
    if _django_app is None:
        logger.info("Initializing Django...")
        os.environ.setdefault("DJANGO_SETTINGS_MODULE", "project.settings")
        from django.core.wsgi import get_wsgi_application
        _django_app = get_wsgi_application()
    import django.conf    django.conf.settings.ROOT_URLCONF = 'settings.ROOT_URLCONF'
        logger.info("Django initialized")
    return _django_app

@app.function_name(name="DjangoRouter")
@app.route(route="{*route}", methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS", "HEAD"])
def http_trigger(req: func.HttpRequest) -> func.HttpResponse:
    from io import BytesIO
    from urllib.parse import urlparse
    
    # Get origin from request
    origin = req.headers.get("Origin", "*")
    
    # Handle OPTIONS preflight immediately
    if req.method == "OPTIONS":
        response = func.HttpResponse(status_code=200)
        response.headers["Access-Control-Allow-Origin"] = origin
        response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, PATCH, OPTIONS, HEAD"
        response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization, Accept"
        response.headers["Access-Control-Allow-Credentials"] = "true"
        response.headers["Access-Control-Max-Age"] = "86400"
        return response
    
    try:
        django_app = get_django_app()
    import django.conf    django.conf.settings.ROOT_URLCONF = 'settings.ROOT_URLCONF'
        
        path = req.route_params.get("route", "")
        path_info = "/api/" + path if path else "/api/"
        logger.info(f"[{req.method}] {path_info}")
        
        # Parse the URL to get host
        parsed_url = urlparse(req.url)
        server_name = parsed_url.hostname or "localhost"
        
        environ = {
            "REQUEST_METHOD": req.method,
            "SCRIPT_NAME": "",
            "PATH_INFO": path_info,
            "QUERY_STRING": parsed_url.query or "",
            "CONTENT_TYPE": req.headers.get("Content-Type", ""),
            "CONTENT_LENGTH": req.headers.get("Content-Length", "0"),
            "SERVER_NAME": server_name,
            "SERVER_PORT": "443",
            "SERVER_PROTOCOL": "HTTP/1.1",
            "wsgi.version": (1, 0),
            "wsgi.url_scheme": "https",
            "wsgi.input": BytesIO(req.get_body()),
            "wsgi.errors": BytesIO(),
            "wsgi.multithread": True,
            "wsgi.multiprocess": False,
            "wsgi.run_once": False,
        }
        
        for header_name, header_value in req.headers.items():
            header_name_upper = header_name.upper().replace("-", "_")
            if header_name_upper not in ("CONTENT_TYPE", "CONTENT_LENGTH"):
                environ[f"HTTP_{header_name_upper}"] = header_value
        
        response_started = False
        status_code = 200
        response_headers = []
        
        def start_response(status, headers, exc_info=None):
            nonlocal response_started, status_code
            if exc_info:
                try:
                    if response_started:
                        raise exc_info[1].with_traceback(exc_info[2])
                finally:
                    exc_info = None
            elif response_started:
                raise RuntimeError("Response already started")
            response_started = True
            status_code = int(status.split(" ", 1)[0])
            response_headers.clear()
            response_headers.extend(headers)
            return lambda s: None
        
        response_body = []
        try:
            app_iter = django_app(environ, start_response)
            try:
                for data in app_iter:
                    response_body.append(data)
            finally:
                if hasattr(app_iter, "close"):
                    app_iter.close()
        except Exception as e:
            logger.exception(f"Django error: {e}")
            status_code = 500
            response_body = [b"Internal Server Error"]
            response_headers = [("Content-Type", "text/plain")]
        
        body = b"".join(response_body)
        response = func.HttpResponse(body, status_code=status_code)
        
        for header_name, header_value in response_headers:
            response.headers[header_name] = str(header_value)
        
        # Add CORS headers to all responses
        response.headers["Access-Control-Allow-Origin"] = origin
        response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, PATCH, OPTIONS, HEAD"
        response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization, Accept"
        response.headers["Access-Control-Allow-Credentials"] = "true"
        
        return response
        
    except Exception as e:
        logger.exception(f"Unhandled error: {e}")
        response = func.HttpResponse(f"Error: {str(e)}".encode(), status_code=500)
        response.headers["Access-Control-Allow-Origin"] = origin
        response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, PATCH, OPTIONS, HEAD"
        response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization, Accept"
        return response
