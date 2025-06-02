from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import action
from drf_yasg.utils import swagger_auto_schema
from rest_framework.exceptions import NotFound
from course.models import Course, Section, Topic
from course.service import create_sections_with_topics, update_section_with_topics
from role.permissions import IsAdminSuperAdminMentor
from user.authentication import CustomJWTAuthentication
from .serializers import SectionSerializer, TopicSerializer, SectionInputSerializer
from rest_framework.parsers import MultiPartParser
from drf_yasg import openapi
from django.core.files.storage import default_storage

class SectionTopicManagementViewSet(viewsets.ViewSet):
    """
    API for managing sections and topics.
    """
    authentication_classes = [CustomJWTAuthentication]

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
    @action(detail=False, methods=['post'], url_path='upload-resource', parser_classes=[MultiPartParser], permission_classes=[IsAuthenticated, IsAdminSuperAdminMentor])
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
    @action(detail=True, methods=['post'], url_path='create', permission_classes=[IsAuthenticated, IsAdminSuperAdminMentor])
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
    
    @swagger_auto_schema(
        method='get',
        operation_summary="Get all sections of a course",
        responses={200: SectionSerializer(many=True)}
    )
    @action(detail=True, methods=['get'], url_path='sections', permission_classes=[IsAuthenticated])
    def list_sections_of_course(self, request, pk=None):
        """
        Get all sections belonging to a specific course.
        `pk` is the course_id from the URL.
        """
        try:
            course = Course.objects.get(pk=pk)
        except Course.DoesNotExist:
            raise NotFound(detail=f"Course with id {pk} not found")

        sections = course.sections.all()
        serializer = SectionSerializer(sections, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @swagger_auto_schema(
        method='get',
        manual_parameters=[
            openapi.Parameter('section_id', openapi.IN_QUERY, description="ID of the section", type=openapi.TYPE_INTEGER, required=True),
        ],
        operation_summary="Get all topics of a section",
        responses={200: TopicSerializer(many=True)}
    )
    @action(detail=False, methods=['get'], url_path='section-topics', permission_classes=[IsAuthenticated])
    def list_topics_of_section(self, request):
        """
        Get all topics belonging to a specific section.
        Requires `section_id` as query param.
        """
        section_id = request.query_params.get('section_id')
        if not section_id:
            return Response({"detail": "Missing required query parameter `section_id`."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            section = Section.objects.get(pk=section_id)
        except Section.DoesNotExist:
            raise NotFound(detail=f"Section with id {section_id} not found")

        topics = section.topics.all()
        serializer = TopicSerializer(topics, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @swagger_auto_schema(
        method='put',
        request_body=SectionInputSerializer,
        operation_summary="Update a section and its topics",
        responses={200: "Section updated successfully", 400: "Validation error"},
    )
    @action(detail=True, methods=['put'], url_path='update-section', permission_classes=[IsAuthenticated, IsAdminSuperAdminMentor])
    def update_section_with_topics(self, request, pk=None):
        """
        Update a specific section and its associated topics.
        `pk` is the section ID.
        """
        try:
            section = Section.objects.get(pk=pk)
        except Section.DoesNotExist:
            raise NotFound(detail=f"Section with id {pk} not found")

        serializer = SectionInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        updated_section = update_section_with_topics(section.id, {**serializer.validated_data, "course": section.course})

        return Response({
            "message": "Section and topics updated successfully",
            "section": SectionSerializer(updated_section).data
        }, status=status.HTTP_200_OK)

    @swagger_auto_schema(
        method='delete',
        operation_summary="Delete a topic by ID",
        responses={204: "Topic deleted successfully", 404: "Topic not found"}
    )
    @action(detail=True, methods=['delete'], url_path='topic', permission_classes=[IsAuthenticated, IsAdminSuperAdminMentor])
    def delete_topic(self, request, pk=None):
        try:
            topic = Topic.objects.get(pk=pk)
        except Topic.DoesNotExist:
            raise NotFound(detail=f"Topic with id {pk} not found")

        topic.delete()
        return Response({"message": f"Topic {pk} deleted successfully"}, status=status.HTTP_204_NO_CONTENT)

    @swagger_auto_schema(
        method='delete',
        operation_summary="Delete a section by ID",
        responses={204: "Section deleted successfully", 404: "Section not found"}
    )
    @action(detail=True, methods=['delete'], url_path='section', permission_classes=[IsAuthenticated, IsAdminSuperAdminMentor])
    def delete_section(self, request, pk=None):
        try:
            section = Section.objects.get(pk=pk)
        except Section.DoesNotExist:
            raise NotFound(detail=f"Section with id {pk} not found")

        section.delete()
        return Response({"message": f"Section {pk} deleted successfully"}, status=status.HTTP_204_NO_CONTENT)