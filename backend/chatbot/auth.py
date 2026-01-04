from rest_framework.authentication import BaseAuthentication
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework import exceptions

class MongoJWTAuthentication(BaseAuthentication):
    """
    Authentication class that trusts JWT claims and does NOT touch Django's User model.
    It expects the token to contain 'user_id' (Mongo ObjectId as string) and 'username'.
    """

    def authenticate(self, request):
        # Delegate token parsing & verification to SimpleJWT
        jwt_auth = JWTAuthentication()
        try:
            result = jwt_auth.authenticate(request)
        except Exception as e:
            raise exceptions.AuthenticationFailed(str(e))

        if result is None:
            return None  # no token / unauthenticated

        user, validated_token = result

        # IMPORTANT: do NOT use user.id as Django PK (it will be wrong with Mongo)
        # Instead, build a lightweight user-like object that only carries username
        class SimpleUser:
            def __init__(self, username):
                self.username = username
                self.is_authenticated = True

        username = validated_token.get("username")
        simple_user = SimpleUser(username=username)

        # Attach token claims for later use if needed
        request.jwt_claims = dict(validated_token)

        return (simple_user, validated_token)
