# Replace the DATABASES section in settings.py

import os

if os.getenv("ENVIRONMENT") == "production" or os.getenv("COSMOS_CONNECTION_STRING"):
    # Production: Use Cosmos DB MongoDB from environment variable (set by Terraform)
    DATABASES = {
        "default": {
            "ENGINE": "djongo",
            "CLIENT": {
                "host": os.getenv("COSMOS_CONNECTION_STRING"),
            },
            "NAME": os.getenv("COSMOS_DATABASE_NAME", "chatdb"),
            "ENFORCE_SCHEMA": False,
        }
    }
else:
    # Local development: SQLite
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": os.path.join(os.path.dirname(__file__), "..", "db.sqlite3"),
        }
    }
