from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import action
from drf_yasg.utils import swagger_auto_schema
from rest_framework.exceptions import NotFound
from course.models import Course, Topic
from course.service import create_sections_with_topics
from utils.helpers import parse_formdata_to_json
from .serializers import SectionSerializer, TopicSerializer, SectionInputSerializer
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.exceptions import ParseError
from drf_yasg import openapi
from django.core.files.storage import default_storage

class SectionTopicManagementViewSet(viewsets.ViewSet):
    """
    API for managing sections and topics.
    """
    @swagger_auto_schema(
        method='post',
        operation_description="Upload a resource file for a Topic (optional topic_id to attach it)",
        manual_parameters=[openapi.Parameter(
                                name='file', in_=openapi.IN_FORM, type=openapi.TYPE_FILE, required=True,
                                description='File to upload',
                            ),  
                        ],
        responses={200: openapi.Response('File uploaded successfully')}
    )
    @action(detail=False, methods=['post'], url_path='upload-resource', parser_classes=[MultiPartParser])
    def upload_resource(self, request):
        file = request.FILES.get('file')
        path = default_storage.save(f'topics/resources/{file.name}', file)
        file_url = default_storage.url(path)
        return Response({'upload_resource': file_url}, status=status.HTTP_200_OK)

    @swagger_auto_schema(
        method='post',
        request_body=SectionInputSerializer(many=True),
        operation_summary="Create multiple sections with topics and resources",
        responses={201: "Sections and topics created successfully", 400: "Validation error"},
    )
    @action(detail=True, methods=['post'], url_path='bulk-create')
    def create_sections_with_topics(self, request, pk=None):
        """
        Create multiple sections and their associated topics with uploaded file URLs.
        `pk` is course_id from URL.
        """
        try:
            course = Course.objects.get(pk=pk)
        except Course.DoesNotExist:
            raise NotFound(detail=f"Course with id {pk} not found")

        serializer = SectionInputSerializer(data=request.data, many=True)
        serializer.is_valid(raise_exception=True)

        sections = []
        for section_data in serializer.validated_data:
            section_data['course'] = course
            section = create_sections_with_topics(section_data)
            sections.append(section)

        return Response({
            "message": "Sections and topics created successfully",
            "sections": SectionSerializer(sections, many=True).data
        }, status=status.HTTP_201_CREATED)
