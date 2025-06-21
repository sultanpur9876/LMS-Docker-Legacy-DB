from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import action
from course.models import Course, Section
from course_engagement.service import get_visible_topics_for_section, mark_section_completion_by_admin, mark_topic_completion, mark_course_as_started
from role.permissions import IsAdminSuperAdminMentor
from user.authentication import CustomJWTAuthentication
from user.models import Users
from .models import CourseAssignment
from .serializers import (
    AssignedUserSerializer,
    CourseAssignmentSerializer,
    CourseStartSerializer,
    MarkSectionCompletionSerializer,
    MarkTopicCompletionSerializer,
    UserAssignedCourseSerializer,
)
from drf_yasg.utils import swagger_auto_schema
from .permission import CanAssignCoursePermission, CanViewAssignedCoursesPermission, IsCourseAssignedPermission
from rest_framework.exceptions import ValidationError
from drf_yasg import openapi

class CourseEngagementViewSet(viewsets.ViewSet):
    authentication_classes = [CustomJWTAuthentication]
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        method='post',
        request_body=CourseAssignmentSerializer,
        operation_description="Assign a course to multiple users.",
        responses={201: 'Courses assigned successfully.', 400: 'Bad Request'}
    )
    @action(detail=False, methods=['post'], url_path='assign-course', permission_classes=[CanAssignCoursePermission])
    def assign_course(self, request):
        serializer = CourseAssignmentSerializer(data=request.data)
        try:
            serializer.is_valid(raise_exception=True)
        except ValidationError as exc:
            if "non_field_errors" in exc.detail:
                return Response({"message": exc.detail["non_field_errors"][0]}, status=status.HTTP_400_BAD_REQUEST)
            return Response({"error": exc.detail}, status=status.HTTP_400_BAD_REQUEST)

        assignments = serializer.save()
        response_data = [{ 
                            "course_id": a.course.id,
                            "user_id": a.user.id,
                            "assigned_at": a.assigned_at
                        } for a in assignments]

        return Response({
            "message": "Course assigned to users successfully.",
            "details": response_data
        }, status=status.HTTP_201_CREATED)

    @swagger_auto_schema(
        method='get',
        manual_parameters=[
            openapi.Parameter('user_id', openapi.IN_QUERY, description="ID of the User", type=openapi.TYPE_INTEGER, required=False),
        ],
        operation_summary="Assign courses to a user",
    )
    @action(detail=False, methods=['get'], url_path='assigned-courses', permission_classes=[CanViewAssignedCoursesPermission])
    def get_assigned_courses(self, request):
        user_id = request.query_params.get('user_id', request.user.id)
        if Users.objects.filter(id=user_id).exists() is False:
            return Response({"error": "User does not exist."}, status=status.HTTP_404_NOT_FOUND)
        try:
            assigned_courses = CourseAssignment.objects.filter(user=user_id)
        except Users.DoesNotExist:
            return Response({"error": "User does not exist."}, status=status.HTTP_404_NOT_FOUND)
        
        serializer = UserAssignedCourseSerializer(assigned_courses, many=True, context={'user_id': user_id})
        return Response(serializer.data, status=status.HTTP_200_OK)
    

    @swagger_auto_schema(
        method='get',
        manual_parameters=[
            openapi.Parameter('course_id', openapi.IN_QUERY, description="ID of the User", type=openapi.TYPE_INTEGER, required=True),
        ],
        operation_summary="Assigned users to a course",
    )
    @action(detail=False, methods=['get'], url_path='assigned-users', permission_classes=[])
    def get_assigned_user(self, request):
        course_id = request.query_params.get('course_id')
        if Course.objects.filter(id=course_id).exists() is False:
            return Response({"error": "Course does not exist."}, status=status.HTTP_404_NOT_FOUND)
        try:
            assigned_courses = CourseAssignment.objects.filter(course=course_id)
        except Users.DoesNotExist:
            return Response({"error": "User does not exist."}, status=status.HTTP_404_NOT_FOUND)
        
        serializer = AssignedUserSerializer(assigned_courses, many=True)
        
        return Response(serializer.data, status=status.HTTP_200_OK)
    

    @swagger_auto_schema(
        method='post',
        request_body=CourseStartSerializer,
        operation_summary="Mark a course as started for a user",
        responses={200: "Course start time updated", 400: "Validation error", 404: "Progress entry not found"}
    )
    @action(detail=False, methods=['post'], url_path='start-course', permission_classes=[IsCourseAssignedPermission])
    def start_course(self, request):
        serializer = CourseStartSerializer(data=request.data)              # @TODO: Slef Assigned courses Logic is pending
        serializer.is_valid(raise_exception=True)

        response_data = mark_course_as_started(serializer.validated_data)

        return Response(response_data, status=status.HTTP_200_OK)
    
    @swagger_auto_schema(
        method='post',
        request_body=MarkTopicCompletionSerializer,
        operation_summary="Mark a Topic as completed for a user",
    )
    @action(detail=False, methods=["post"], permission_classes=[])
    def mark_topic_complete(self, request):
        serializer = MarkTopicCompletionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        topic_id = serializer.validated_data.get('topic_id')
        user_id = serializer.validated_data.get('user_id')
        course_id = serializer.validated_data.get('course_id')
        section_id = serializer.validated_data.get('section_id')

        result = mark_topic_completion(request.user, topic_id, user_id, course_id, section_id)

        return Response(
            {"message": result.get("message"), "is_fully_completed": result.get("is_fully_completed")},
            status=result.get("status", status.HTTP_200_OK)
        )
        
    @swagger_auto_schema(
        method='get',
        manual_parameters=[
            openapi.Parameter('user_id', openapi.IN_QUERY, description="User ID", type=openapi.TYPE_INTEGER),
            openapi.Parameter('course_id', openapi.IN_QUERY, description="Course ID", type=openapi.TYPE_INTEGER, required=True),
        ],
        operation_summary="Get sections of a course with visible topics",
    )
    @action(detail=False, methods=['get'], url_path='course-structure')
    def course_structure(self, request):
        user_id = request.query_params.get('user_id')
        course_id = request.query_params.get('course_id')

        if not course_id:
            return Response({"error": "course_id is required"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = Users.objects.get(id=user_id)
            course = Course.objects.get(id=course_id)
        except Users.DoesNotExist:
            return Response({"error": "User does not exist"}, status=status.HTTP_404_NOT_FOUND)
        except Course.DoesNotExist:
            return Response({"error": "Course does not exist"}, status=status.HTTP_404_NOT_FOUND)

        sections = Section.objects.filter(coursesection__course=course).all()

        serializer = get_visible_topics_for_section(
            sections, user, course_id
        )

        return Response(serializer, status=status.HTTP_200_OK)


    @swagger_auto_schema(
        method='post',
        request_body=MarkSectionCompletionSerializer,
        operation_summary="Mark a Section as completed for a user (Point person/Admin only)",
    )
    @action(detail=False, methods=["post"], permission_classes=[IsAuthenticated])
    def mark_section_complete(self, request):
        serializer = MarkSectionCompletionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.validated_data['user_id']
        course = serializer.validated_data['course_id']
        section = serializer.validated_data['section_id']

        result = mark_section_completion_by_admin(request.user, user, course, section)

        if 'error' in result:
            return Response({"error": result['error']}, status=result['status'])

        return Response(
            {"message": result['message'], "is_completed": result['is_completed']},
            status=result['status']
        )
    
    @swagger_auto_schema(
        method='post',
        request_body=CourseStartSerializer,
        operation_summary="Unassign a course from a user",
        responses={
                    200: "Course unassigned successfully", 404: "Course assignment not found", 400: "Invalid input"
                  }
    )
    @action(detail=False, methods=['post'], url_path='unassign-course', permission_classes=[IsAdminSuperAdminMentor])
    def unassign_course(self, request):
        serializer = CourseStartSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.validated_data['user_id']
        course = serializer.validated_data['course_id']

        try:
            assignment = CourseAssignment.objects.get(user=user, course=course)
            assignment.delete()
            return Response({
                "message": f"Course '{course.title}' unassigned from user '{user.name}' successfully."
            }, status=status.HTTP_200_OK)
        except CourseAssignment.DoesNotExist:
            return Response({
                "error": "Course assignment not found for the given user and course."
            }, status=status.HTTP_404_NOT_FOUND)