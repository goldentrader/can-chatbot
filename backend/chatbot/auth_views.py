from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from .mongo_models import MongoUser
from mongoengine.errors import NotUniqueError

@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    username = request.data.get('username')
    email = request.data.get('email')
    password = request.data.get('password')
    password2 = request.data.get('password2')
    
    if not all([username, email, password, password2]):
        return Response({'error': 'All fields required'}, status=status.HTTP_400_BAD_REQUEST)
    
    if password != password2:
        return Response({'error': 'Passwords do not match'}, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        user = MongoUser(username=username, email=email)
        user.set_password(password)
        user.save()
        
        refresh = RefreshToken()
        refresh["user_id"] = str(user.pk)
        refresh['username'] = user.username
        
        return Response({
            'message': 'User registered successfully',
            'user': {'username': user.username, 'email': user.email},
            'tokens': {
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            }
        }, status=status.HTTP_201_CREATED)
    except NotUniqueError:
        return Response({'error': 'Username or email already exists'}, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    username = request.data.get('username')
    password = request.data.get('password')
    
    if not username or not password:
        return Response({'error': 'Username and password required'}, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        user = MongoUser.objects(username=username).first()
        if user and user.check_password(password):
            refresh = RefreshToken()
            refresh["user_id"] = str(user.pk)
            refresh['username'] = user.username
            
            return Response({
                'tokens': {
                    'refresh': str(refresh),
                    'access': str(refresh.access_token),
                },
                'user': {'username': user.username, 'email': user.email}
            })
        else:
            return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout(request):
    return Response({'message': 'Logout successful'})

@api_view(['POST'])
@permission_classes([AllowAny])
def refresh_token(request):
    refresh_token = request.data.get('refresh')
    if not refresh_token:
        return Response({'error': 'Refresh token required'}, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        refresh = RefreshToken(refresh_token)
        return Response({'access': str(refresh.access_token)})
    except Exception as e:
        return Response({'error': 'Invalid refresh token'}, status=status.HTTP_401_UNAUTHORIZED)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_profile(request):
    # Simple placeholder using MongoUser username from JWT
    return Response({
        'message': 'Profile endpoint',
        'username': getattr(request.user, "username", None)
    })

@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def update_profile(request):
    # Minimal stub to satisfy existing imports / URLs
    return Response({'message': 'Update profile endpoint'})
