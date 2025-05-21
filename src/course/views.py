from rest_framework import viewsets
from django_filters.rest_framework import DjangoFilterBackend
from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response
from rest_framework import status
from .models import Course
from .serializers import CourseListSerializer, CourseSerializer
from role.permissions import IsAdminSuperAdminMentor
from user.authentication import CustomJWTAuthentication


domain_param = openapi.Parameter(
    'domain', openapi.IN_QUERY, description="Filter by domain ID", type=openapi.TYPE_INTEGER
)

tags_param = openapi.Parameter(
    'tags', openapi.IN_QUERY, description="Filter by tag ID (can be multiple)", type=openapi.TYPE_INTEGER, required=False
)

is_draft_param = openapi.Parameter(
    'is_draft', openapi.IN_QUERY, description="Filter by draft status (true/false)", type=openapi.TYPE_BOOLEAN
)
get_count_param = openapi.Parameter(
    'get_count', openapi.IN_QUERY, description="Get the count of courses", type=openapi.TYPE_BOOLEAN
)
class CourseViewSet(viewsets.ModelViewSet):
    queryset = Course.objects.all().order_by('-created_at')
    serializer_class = CourseSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['domain', 'tags','is_draft']
    authentication_classes = [CustomJWTAuthentication]
    parser_classes = [MultiPartParser, FormParser]

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAuthenticated(), IsAdminSuperAdminMentor()]
        if self.action in ['list','retrieve']:
            return [IsAuthenticated()]
        return super().get_permissions()

    def get_serializer_class(self):
        if self.action == 'list':
            return CourseListSerializer
        return CourseSerializer
    
    def get_serializer(self, *args, **kwargs):
        """
            Override get_serializer to convert comma-separated 'tag_ids' strings into lists.

            When sending data via form-data or multipart requests, lists may arrive as strings 
            (e.g., "1,2,3"), but the serializer expects a list of integers. This conversion 
            prevents validation errors by parsing the string into a proper list before 
            deserialization.
        """
        data = kwargs.get('data')
        if data and 'tag_ids' in data and isinstance(data['tag_ids'], str):
            # convert "1,2" string to list [1, 2]
            data = data.copy()
            data.setlist('tag_ids', data['tag_ids'].split(','))
            kwargs['data'] = data
        return super().get_serializer(*args, **kwargs)


    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


    @swagger_auto_schema(
        operation_summary="Get all courses",
        operation_description="Retrieve all courses. You can filter by domain and tags.",
        manual_parameters=[domain_param, tags_param, is_draft_param, get_count_param],
        responses={200: CourseListSerializer(many=True)}

    )
    def list(self, request, *args, **kwargs):
        get_count = request.query_params.get('get_count') in ['true', 'True', '1']

        if get_count:
            count = self.filter_queryset(self.get_queryset()).count()
            return Response({'count': count}, status=status.HTTP_200_OK)

        return super().list(request, *args, **kwargs)
