from rest_framework import status, viewsets
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from drf_yasg.utils import swagger_auto_schema
from rest_framework.decorators import action
from role.permissions import IsAdminSuperAdmin
from user.authentication import CustomJWTAuthentication
from . import services
from .serializers import MentorMenteeListSerializer

class MentorMenteeViewSet(viewsets.ViewSet):
    authentication_classes = [CustomJWTAuthentication]
    permission_classes = [IsAuthenticated, IsAdminSuperAdmin]

    def _validate_request_data(self, data):
        """
        Common schema validation for all actions. The data is expected to be in the form of a list of mentor-mentee mappings.
        """
        serializer = MentorMenteeListSerializer(data={"mentor_mentees": data})
        if not serializer.is_valid():
            return False, Response(serializer.errors, status=400)
        return True, None

    @swagger_auto_schema(
        operation_description="Create mentor-mentee relationships.",
        request_body=MentorMenteeListSerializer,  
        responses={201: MentorMenteeListSerializer} 
    )
    def create(self, request):
        """
        Create mentor-mentee relationships.
        """
        is_valid, error_response = self._validate_request_data(request.data)
        if not is_valid:
            return error_response

        response = services.bulk_create_mentor_mentees(request.data)
        return Response(response, status=status.HTTP_201_CREATED)

    @swagger_auto_schema(
        operation_description="Update mentor-mentee relationships.",
        request_body=MentorMenteeListSerializer, 
        responses={200: MentorMenteeListSerializer}
    )
    @action(methods=['put'], detail=False, url_path='update')
    def update_mentor_mantee(self, request):
        """
        Update mentor-mentee relationships.
        """
        is_valid, error_response = self._validate_request_data(request.data)
        if not is_valid:
            return error_response

        response = services.bulk_update_mentor_mentees(request.data)
        return Response(response, status=status.HTTP_200_OK)

    @swagger_auto_schema(
        operation_description="Delete mentor-mentee relationships.",
        request_body=MentorMenteeListSerializer, 
        responses={200: MentorMenteeListSerializer}
    )
    @action(methods=['delete'], detail=False, url_path='delete')
    def delete(self, request):
        """
        Delete mentor-mentee relationships.
        """
        is_valid, error_response = self._validate_request_data(request.data)
        if not is_valid:
            return error_response

        response = services.bulk_delete_mentor_mentees(request.data)
        return Response(response, status=status.HTTP_200_OK)
