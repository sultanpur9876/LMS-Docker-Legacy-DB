from user.models import Users
from rest_framework_simplejwt.tokens import RefreshToken

def check_user_by_email(email: str):
    try:
        user = Users.objects.get(email=email)
        refresh = RefreshToken.for_user(user)
        return {
            "exists": True,
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        }
    except Users.DoesNotExist:
        return None

