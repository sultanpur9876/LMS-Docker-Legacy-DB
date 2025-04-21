from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
from rest_framework.permissions import IsAuthenticated
from user.authentication import CustomJWTAuthentication
from utils.helpers import get_user_or_none

from .models import RoleUser
from .serializers import RoleAssignmentSerializer, RoleDetailSerializer
from .permissions import CanAssignRole

class RoleUserViewSet(viewsets.ViewSet):
    authentication_classes = [CustomJWTAuthentication]

    @swagger_auto_schema(
        method='post',
        request_body=RoleAssignmentSerializer,
        operation_summary="Assign role to user",
        responses={ 200: openapi.Response(description="Role assigned successfully"), 400: "Validation error"},
    )
    @action(detail=False, methods=['post'], url_path='assign', permission_classes=[IsAuthenticated, CanAssignRole])
    def assign_role(self, request):
        user = get_user_or_none(request.data.get('ep_user_id'))
        if not user:
            return Response({"error": "User not found."}, status=status.HTTP_404_NOT_FOUND)
        # If no group is provided, remove the role
        if 'group' not in request.data or request.data['group'] in [None, ""]:
            deleted, _ = RoleUser.objects.filter(ep_user_id=user.id).delete()
            return Response({
                "message": "Role removed successfully" if deleted else "No role to remove"
            }, status=status.HTTP_200_OK)
        
        serializer = RoleAssignmentSerializer(data=request.data)
        if serializer.is_valid():
            instance, created = RoleUser.objects.update_or_create(
                ep_user_id=serializer.validated_data['ep_user_id'],
                defaults={'group': serializer.validated_data['group']}
            )
            return Response({
                "message": "Role assigned successfully",
                "created": created
            }, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(
        method='get',
        manual_parameters=[openapi.Parameter('ep_user_id', openapi.IN_QUERY, type=openapi.TYPE_INTEGER, required=True)],
        operation_summary="Get role of user",
        responses={ 200: RoleDetailSerializer, 400: "ep_user_id missing", 404: "Role not found"}
    )
    @action(detail=False, methods=['get'], url_path='get-role')
    def get_role(self, request):
        ep_user_id = request.query_params.get('ep_user_id')
        if not ep_user_id:
            return Response({"error": "ep_user_id is required"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            role = RoleUser.objects.get(ep_user_id=ep_user_id)
            serializer = RoleDetailSerializer(role)
            return Response(serializer.data, status=status.HTTP_200_OK)
        except RoleUser.DoesNotExist:
            return Response({"error": "Role not found for user"}, status=status.HTTP_404_NOT_FOUND)
