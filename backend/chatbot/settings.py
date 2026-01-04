
# Custom authentication for MongoDB users - disables Django User model lookup
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'chatbot.auth.MongoJWTAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
}

# Disable SimpleJWT's user model lookup
SIMPLE_JWT = {
    'USER_ID_FIELD': 'username',  # Use username instead of id
    'USER_ID_CLAIM': 'username',  # JWT claim name
}
