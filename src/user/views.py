from rest_framework.decorators import action
from rest_framework import status, viewsets
from rest_framework.response import Response
from drf_yasg.utils import swagger_auto_schema
from rest_framework.permissions import IsAuthenticated
from .serializers import EmailInputSerializer, UserSerializer
from .service import check_user_by_email
from .authentication import CustomJWTAuthentication

class UserViewSet(viewsets.ViewSet):
    authentication_classes = [CustomJWTAuthentication]

    @swagger_auto_schema(
        method='post',
        request_body=EmailInputSerializer,
        operation_description="Check if a user exists by email in the legacy database (ep_db).",
        responses={200: 'User exists', 404: 'User not found'}
    )
    @action(detail=False, methods=['post'], url_path='check-user')
    def check_user(self, request):

        serializer = EmailInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data['email']
        user_data = check_user_by_email(email)

        if user_data:
            return Response(user_data, status=status.HTTP_200_OK)
        else:
            return Response({"exists": False}, status=status.HTTP_404_NOT_FOUND)

    @swagger_auto_schema(
        method='get',
        operation_description="Get the details of the currently logged-in user based on the access token",
        responses={200: UserSerializer, 401: 'Unauthorized'},
    )
    @action(detail=False, methods=['get'], url_path='me', permission_classes=[IsAuthenticated])
    def get_current_user(self, request):
        user =request.user        
        if user:
            user_serializer = UserSerializer(user)
            return Response(user_serializer.data, status=status.HTTP_200_OK)
        else:
            return Response({"detail": "Invalid or expired token"}, status=status.HTTP_401_UNAUTHORIZED)
