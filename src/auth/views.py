from auth.service import google_get_access_token, google_get_user_info
from rest_framework.decorators import action
from rest_framework import status, viewsets
from rest_framework.response import Response
from drf_yasg.utils import swagger_auto_schema
from rest_framework_simplejwt.tokens import RefreshToken,TokenError
from drf_yasg import openapi
from django.shortcuts import redirect
from urllib.parse import urlencode
from auth.serializers import InputSerializer
from django.conf import settings

from user.service import check_user_by_email

class GoogleLoginViewSet(viewsets.ViewSet):
    @swagger_auto_schema(
        method='get',
        operation_description="Check if a user exists by email in the legacy database (ep_db).",
        responses={200: 'User exists', 404: 'User not found'}
    )
    @action(detail=False, methods=["get"], url_path="callback")
    def login(self, request):
        input_serializer = InputSerializer(data=request.GET)
        input_serializer.is_valid(raise_exception=True)
        
        front_end_request_origin = request.headers.get('origin', '').lower()
        
        validated_data = input_serializer.validated_data
        code = validated_data.get('code')
        error = validated_data.get('error')

        login_url = f'{settings.BASE_FRONTEND_URL}/login'

        if error or not code:
            params = urlencode({'error': error})
            return redirect(f'{login_url}?{params}')

        redirect_uri = settings.LOCAL_REDIRECT_URI if 'localhost' in front_end_request_origin else settings.REDIRECT_URI

        access_token = google_get_access_token(code=code, redirect_uri=redirect_uri)
        user_data = google_get_user_info(access_token=access_token)
        user = check_user_by_email(user_data['email'])
        if user:
            return Response(user, status=status.HTTP_200_OK)
        else:
            return Response({"exists": False}, status=status.HTTP_404_NOT_FOUND)
        
class TokenRefreshViewSet(viewsets.ViewSet):
    @swagger_auto_schema(
        method='post',
        operation_description="Refresh access token using refresh token",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=['refresh'],
            properties={
                'refresh': openapi.Schema(type=openapi.TYPE_STRING, description='Refresh Token')
            },
        ),
        responses={
            200: openapi.Response(description='Access token returned'),
            400: "Bad Request",
            401: "Unauthorized"
        }
    )
    @action(detail=False, methods=["post"], url_path="token")
    def refresh_access_token(self, request):
        refresh_token = request.data.get("refresh")

        if not refresh_token:
            return Response({"detail": "Refresh token is required."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            refresh = RefreshToken(refresh_token)
            access_token = str(refresh.access_token)
            return Response({"access": access_token}, status=status.HTTP_200_OK)
        
        except TokenError as e:
            return Response({"detail": "Invalid or expired refresh token."}, status=status.HTTP_401_UNAUTHORIZED)