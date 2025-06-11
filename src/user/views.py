from rest_framework.decorators import action
from rest_framework import status, viewsets
from rest_framework.response import Response
from drf_yasg.utils import swagger_auto_schema
from rest_framework.permissions import IsAuthenticated
from django.core.cache import cache
from drf_yasg import openapi
from django.conf import settings
from role.permissions import IsAdminSuperAdmin, IsMentorOfUser
from user.models import Users
from .serializers import EmailInputSerializer, UserListSerializer, UserSerializer
from .service import check_user_by_email, filter_users, get_all_users, get_active_mentors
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
        cache_key = f"user_data_{user.id}"
        cached_data = cache.get(cache_key)
        # if cached_data:
        #     return Response(cached_data, status=status.HTTP_200_OK)        
        if user:
            user_serializer = UserSerializer(user)
            data = user_serializer.data
            cache.set(cache_key, data, timeout=600)
            return Response(data, status=status.HTTP_200_OK)
        else:
            return Response({"detail": "Invalid or expired token"}, status=status.HTTP_401_UNAUTHORIZED)

    @swagger_auto_schema(
        method='get',
        operation_description="Get all users with optional filters (location, domain, designation, new_joinee)",
        manual_parameters=[
            openapi.Parameter('location', openapi.IN_QUERY, type=openapi.TYPE_INTEGER),
            openapi.Parameter('domain', openapi.IN_QUERY, type=openapi.TYPE_INTEGER),
            openapi.Parameter('designation', openapi.IN_QUERY, type=openapi.TYPE_INTEGER),
            openapi.Parameter('new_joinee', openapi.IN_QUERY, type=openapi.TYPE_BOOLEAN),
            openapi.Parameter('new_employee', openapi.IN_QUERY, type=openapi.TYPE_BOOLEAN),
            openapi.Parameter('get_user_count', openapi.IN_QUERY, type=openapi.TYPE_BOOLEAN),
        ],
        responses={200: UserListSerializer(many=True)}
    )
    @action(detail=False, methods=['get'], url_path='list', permission_classes=[IsAuthenticated, IsAdminSuperAdmin])
    def list_users(self, request):
        location = request.query_params.get('location')
        domain = request.query_params.get('domain')
        designation = request.query_params.get('designation')
        new_joinee = request.query_params.get('new_joinee') in ['true', 'True', '1']
        new_employee = request.query_params.get('new_employee') in ['true', 'True', '1']
        get_user_count = request.query_params.get('get_user_count') in ['true', 'True', '1']

        users = get_all_users()
        filtered_users = filter_users(users, location, domain, designation, new_joinee, new_employee, get_user_count)
        if get_user_count:
            return Response({"count": filtered_users}, status=status.HTTP_200_OK)

        serializer = UserListSerializer(filtered_users, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
    
    @swagger_auto_schema(
        method='get',
        operation_description="Get detail of User from the legacy database (ep_db).",
        responses={200: 'User details', 404: 'User not found'}
    )
    @action(detail=True, methods=['get'], url_path='detail', permission_classes=[IsAuthenticated, IsAdminSuperAdmin, IsMentorOfUser])
    def user_detail(self, request, pk=None):
        try:
            user = Users.active.get(pk=pk)
        except Users.DoesNotExist:
            return Response({"detail": "User not found"}, status=status.HTTP_404_NOT_FOUND)

        serializer = UserSerializer(user)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @swagger_auto_schema(
        method='get',
        operation_description="Search for users by name or email using a single query parameter.",
        manual_parameters=[
            openapi.Parameter('query', openapi.IN_QUERY, type=openapi.TYPE_STRING, description="Name or email of the user to search for"),
        ],
        responses={200: UserListSerializer(many=True), 404: 'No users found'}
    )
    @action(detail=False, methods=['get'], url_path='search', permission_classes=[IsAuthenticated])
    def search_users(self, request):
        query = request.query_params.get('query')

        if not query:
            return Response({"detail": "Please provide a query to search."}, status=status.HTTP_400_BAD_REQUEST)

        users = Users.active.filter(name__icontains=query) | Users.active.filter(email__icontains=query)

        if not users.exists():
            return Response({"detail": "No users found."}, status=status.HTTP_404_NOT_FOUND)

        serializer = UserListSerializer(users, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
     
    @action(detail=False, methods=['get'], url_path='list/mentors', permission_classes=[IsAuthenticated, IsAdminSuperAdmin])
    def get_mentors(self, request):
        """ Fetch all active mentors."""

        mentors = get_active_mentors()

        if not mentors.exists():
            return Response({"message": "No mentors found."}, status=status.HTTP_404_NOT_FOUND)

        serializer = UserListSerializer(mentors, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)