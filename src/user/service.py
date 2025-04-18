from user.models import Users
from rest_framework_simplejwt.tokens import RefreshToken, AccessToken

def check_user_by_email(email: str):
    try:
        user = Users.objects.get(email=email)
        print(user)
        refresh = RefreshToken.for_user(user)
        return {
            "exists": True,
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        }
    except Users.DoesNotExist:
        return None

def get_user_from_token(token: str):
    try:
        access_token = AccessToken(token)
        user_id = access_token['user_id']
        user = Users.objects.get(id=user_id)
        return user
    except (Users.DoesNotExist, KeyError, ValueError):
        return None
