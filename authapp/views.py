from django.contrib.auth import authenticate
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from .serializers import LoginSerializer, RefreshSerializer
from .authentication import generate_access_token, generate_refresh_token
import jwt
from django.conf import settings

@api_view(['POST'])
@permission_classes([AllowAny])
def login_view(request):
    serializer = LoginSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    user = authenticate(username=serializer.validated_data['username'],
                        password=serializer.validated_data['password'])
    if not user:
        return Response({'detail': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)

    access = generate_access_token(user)
    refresh = generate_refresh_token(user)
    return Response({'access': access, 'refresh': refresh})

@api_view(['POST'])
@permission_classes([AllowAny])
def refresh_view(request):
    serializer = RefreshSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    token = serializer.validated_data['refresh']
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=['HS256'])
    except jwt.ExpiredSignatureError:
        return Response({'detail': 'Refresh token expired'}, status=status.HTTP_401_UNAUTHORIZED)
    except jwt.InvalidTokenError:
        return Response({'detail': 'Invalid token'}, status=status.HTTP_401_UNAUTHORIZED)

    if payload.get('type') != 'refresh':
        return Response({'detail': 'Not a refresh token'}, status=status.HTTP_400_BAD_REQUEST)

    from django.contrib.auth.models import User
    try:
        user = User.objects.get(id=payload.get('user_id'))
    except User.DoesNotExist:
        return Response({'detail': 'User not found'}, status=status.HTTP_404_NOT_FOUND)

    new_access = generate_access_token(user)
    return Response({'access': new_access})

@api_view(['GET'])
def protected_view(request):
    # DRF permissions/authentication are global in settings.py
    return Response({'message': f'Hello, {request.user.username}! Protected content.'})
