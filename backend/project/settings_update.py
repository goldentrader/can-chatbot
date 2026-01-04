import os
import re

with open('project/settings.py', 'r') as f:
    content = f.read()

# Replace DATABASES section - use SQLite for Django, pymongo for direct Cosmos access
new_db_config = '''# Database: SQLite for Django ORM (migrations, admin, auth)
# We'll use pymongo directly for chatbot conversations in Cosmos DB
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": "/tmp/db.sqlite3" if os.getenv("ENVIRONMENT") == "production" else BASE_DIR / "db.sqlite3",
    }
}

# Cosmos DB connection for chatbot data (using pymongo directly, not Django ORM)
COSMOS_CONNECTION_STRING = os.getenv("COSMOS_CONNECTION_STRING")
COSMOS_DATABASE_NAME = os.getenv("COSMOS_DATABASE_NAME", "chatdb")'''

pattern = r'# Database:.*?^\s*\}'
content = re.sub(pattern, new_db_config, content, flags=re.MULTILINE | re.DOTALL)

with open('project/settings.py', 'w') as f:
    f.write(content)

print("✅ Updated to use SQLite for Django + pymongo for Cosmos")
