import jwt
import datetime
from django.conf import settings
from django.contrib.auth.models import User
from rest_framework import authentication, exceptions

def _utcnow():
    return datetime.datetime.utcnow()

def generate_access_token(user):
    exp = _utcnow() + datetime.timedelta(seconds=settings.JWT_ACCESS_TOKEN_LIFETIME)
    payload = {'user_id': user.id, 'type': 'access', 'exp': exp}
    token = jwt.encode(payload, settings.SECRET_KEY, algorithm='HS256')
    return token

def generate_refresh_token(user):
    exp = _utcnow() + datetime.timedelta(seconds=settings.JWT_REFRESH_TOKEN_LIFETIME)
    payload = {'user_id': user.id, 'type': 'refresh', 'exp': exp}
    token = jwt.encode(payload, settings.SECRET_KEY, algorithm='HS256')
    return token

class JWTAuthentication(authentication.BaseAuthentication):
    keyword = 'Bearer'

    def authenticate(self, request):
        auth_header = request.headers.get('Authorization')
        if not auth_header:
            return None

        parts = auth_header.split()
        if len(parts) != 2 or parts[0].lower() != self.keyword.lower():
            raise exceptions.AuthenticationFailed('Invalid Authorization header')

        token = parts[1]
        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=['HS256'])
        except jwt.ExpiredSignatureError:
            raise exceptions.AuthenticationFailed('Token expired')
        except jwt.InvalidTokenError:
            raise exceptions.AuthenticationFailed('Invalid token')

        if payload.get('type') != 'access':
            raise exceptions.AuthenticationFailed('Not an access token')

        try:
            user = User.objects.get(id=payload.get('user_id'))
        except User.DoesNotExist:
            raise exceptions.AuthenticationFailed('User not found')

        return (user, None)
