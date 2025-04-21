from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import InvalidToken
from rest_framework import exceptions
from .models import Users

class CustomJWTAuthentication(JWTAuthentication):

    def get_user(self, validated_token) -> Users:
        try:
            user_id = validated_token["user_id"]
        except KeyError:
            raise InvalidToken("Token contained no recognizable user identification")

        try:
            user = Users.objects.get(pk=user_id)
        except Users.DoesNotExist:
            raise exceptions.AuthenticationFailed("User not found", code="user_not_found")

        return user
