"""
Authentication endpoints for user registration, login, and token management
"""
import logging
from rest_framework import status, viewsets
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.contrib.auth.models import User
from django.contrib.auth import authenticate
from chatbot.auth import get_tokens_for_user, TokenBlacklist
from chatbot.serializers import UserSerializer

logger = logging.getLogger(__name__)


@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    """
    User registration endpoint
    POST /api/auth/register/
    {
        "username": "user@example.com",
        "email": "user@example.com",
        "password": "securepassword"
    }
    """
    username = request.data.get('username')
    email = request.data.get('email')
    password = request.data.get('password')
    
    if not all([username, email, password]):
        return Response(
            {'error': 'Username, email, and password are required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    if User.objects.filter(username=username).exists():
        return Response(
            {'error': 'Username already exists'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    if User.objects.filter(email=email).exists():
        return Response(
            {'error': 'Email already registered'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )
        
        tokens = get_tokens_for_user(user)
        logger.info(f"User registered: {username}")
        
        return Response({
            'message': 'User registered successfully',
            'user': UserSerializer(user).data,
            'tokens': tokens
        }, status=status.HTTP_201_CREATED)
    
    except Exception as e:
        logger.exception(f"Registration failed: {e}")
        return Response(
            {'error': f'Registration failed: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    """
    User login endpoint
    POST /api/auth/login/
    {
        "username": "user@example.com",
        "password": "securepassword"
    }
    """
    username = request.data.get('username')
    password = request.data.get('password')
    
    if not all([username, password]):
        return Response(
            {'error': 'Username and password are required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    user = authenticate(username=username, password=password)
    
    if user is None:
        logger.warning(f"Failed login attempt for user: {username}")
        return Response(
            {'error': 'Invalid credentials'},
            status=status.HTTP_401_UNAUTHORIZED
        )
    
    try:
        tokens = get_tokens_for_user(user)
        logger.info(f"User logged in: {username}")
        
        return Response({
            'message': 'Login successful',
            'user': UserSerializer(user).data,
            'tokens': tokens
        }, status=status.HTTP_200_OK)
    
    except Exception as e:
        logger.exception(f"Login failed: {e}")
        return Response(
            {'error': f'Login failed: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout(request):
    """
    User logout endpoint (adds token to blacklist)
    POST /api/auth/logout/
    """
    token = request.auth
    if token:
        TokenBlacklist.add(str(token))
    
    logger.info(f"User logged out: {request.user.username}")
    return Response(
        {'message': 'Logged out successfully'},
        status=status.HTTP_200_OK
    )


@api_view(['POST'])
@permission_classes([AllowAny])
def refresh_token(request):
    """
    Refresh JWT token
    POST /api/auth/refresh/
    {
        "refresh": "refresh_token_here"
    }
    """
    refresh_token = request.data.get('refresh')
    
    if not refresh_token:
        return Response(
            {'error': 'Refresh token is required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        from rest_framework_simplejwt.tokens import RefreshToken
        token = RefreshToken(refresh_token)
        
        return Response({
            'access': str(token.access_token),
            'refresh': str(token)
        }, status=status.HTTP_200_OK)
    
    except Exception as e:
        logger.exception(f"Token refresh failed: {e}")
        return Response(
            {'error': 'Invalid or expired refresh token'},
            status=status.HTTP_401_UNAUTHORIZED
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_profile(request):
    """
    Get current user profile
    GET /api/auth/profile/
    """
    return Response(
        UserSerializer(request.user).data,
        status=status.HTTP_200_OK
    )


@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def update_profile(request):
    """
    Update user profile
    PUT /api/auth/profile/
    """
    user = request.user
    
    if 'email' in request.data:
        email = request.data.get('email')
        if User.objects.filter(email=email).exclude(id=user.id).exists():
            return Response(
                {'error': 'Email already in use'},
                status=status.HTTP_400_BAD_REQUEST
            )
        user.email = email
    
    if 'first_name' in request.data:
        user.first_name = request.data.get('first_name')
    
    if 'last_name' in request.data:
        user.last_name = request.data.get('last_name')
    
    user.save()
    logger.info(f"Profile updated: {user.username}")
    
    return Response(
        UserSerializer(user).data,
        status=status.HTTP_200_OK
    )
