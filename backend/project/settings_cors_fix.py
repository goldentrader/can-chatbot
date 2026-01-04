# Add to settings.py at the bottom

# Temporary: Allow all origins for debugging
CORS_ALLOW_ALL_ORIGINS = True

# Or keep the list and add wildcard matching
CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://localhost:5173", 
    "https://can2026frontend.z1.web.core.windows.net",
]
