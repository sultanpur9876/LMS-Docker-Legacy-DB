from rest_framework import status, viewsets
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from drf_yasg.utils import swagger_auto_schema
from rest_framework.decorators import action
from drf_yasg import openapi
from course_engagement.models import CourseAssignment
from course_engagement.serializers import UserAssignedCourseSerializer
from mentorship.models import MentorMentee
from mytodo.serializers import ToDoAssignmentOutputSerializer
from mytodo.service import get_assigned_todos
from role.permissions import IsAdminSuperAdmin, IsAdminSuperAdminMentor
from slack_integration.models import SlackUser
from user.authentication import CustomJWTAuthentication
from user.models import Users
from user.serializers import UserSerializer
from . import services
from .serializers import MentorMenteeListSerializer
from django.conf import settings
class MentorMenteeViewSet(viewsets.ViewSet):
    authentication_classes = [CustomJWTAuthentication]
    permission_classes = [IsAuthenticated, IsAdminSuperAdmin]

    def _validate_request_data(self, data):
        """
        Common schema validation for all actions. The data is expected to be in the form of a list of mentor-mentee mappings.
        """
        serializer = MentorMenteeListSerializer(data=data)
        if not serializer.is_valid():
            return False, Response(serializer.errors, status=400)
        return True, None

    @swagger_auto_schema(
        operation_description="Assign Mentor to Mentee.",
        request_body=MentorMenteeListSerializer,  
        responses={201: MentorMenteeListSerializer} 
    )
    def create(self, request):
        """
            Assigns a mentor to one or more mentees.
            - One Mentee can have only one Mentor.
            - User with roles Admin cannot be a Mentee.
        """
        is_valid, error_response = self._validate_request_data(request.data)
        if not is_valid:
            return error_response
        data = request.data["mentor_mentees"]
        existing_assignments = MentorMentee.objects.filter(mentee_id__in=data[0]['mentees']).prefetch_related('mentee')
        if existing_assignments.exists():
            mentee_names = [assignment.mentee.name for assignment in existing_assignments]
            return Response({"message": "Mentor already assigned to .", "mentees": mentee_names}, status=status.HTTP_400_BAD_REQUEST)
        
        # Check if mentor already has a mentee assigned @TODO below check will be removed from 2nd phase
        existing_mentor_assignment = services.get_mentees_for_mentor(data[0]["mentor"])
        if existing_mentor_assignment:
            return Response({
                "message": f"Mentor already has a mentee assigned."
            }, status=status.HTTP_400_BAD_REQUEST)
            
        response = services.bulk_create_mentor_mentees(data)
        return Response(response, status=status.HTTP_201_CREATED)

    @swagger_auto_schema(
        operation_description="Change/Update mentor.",
        request_body=MentorMenteeListSerializer, 
        responses={200: MentorMenteeListSerializer}
    )
    @action(methods=['put'], detail=False, url_path='update')
    def update_mentor_mantee(self, request):
        """
        Change or update mentor.
        """
        is_valid, error_response = self._validate_request_data(request.data)
        if not is_valid:
            return error_response

        response = services.bulk_update_mentor_mentees(request.data["mentor_mentees"])
        if 'error' in response:
            return Response(response, status=status.HTTP_404_NOT_FOUND)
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

        response = services.bulk_delete_mentor_mentees(request.data["mentor_mentees"])
        return Response(response, status=status.HTTP_200_OK)

    @swagger_auto_schema(
        operation_description="Get all mentees of a given mentor. If no ID is passed, defaults to the logged-in user.",
        manual_parameters=[
            openapi.Parameter('user_id', openapi.IN_QUERY, description="Mentor's User ID", type=openapi.TYPE_INTEGER, required=False)
        ]
    )
    @action(detail=False, methods=['get'], url_path='mentees', permission_classes=[IsAuthenticated, IsAdminSuperAdminMentor])
    def get_mentees_for_mentor(self, request):

        if request.user.role == 'Mentor':  
                user_id = request.user.id
        else:
            user_id = request.query_params.get('user_id') or request.user.id

        mentee_relations = services.get_mentees_for_mentor(user_id)
        mentees = [rel.mentee for rel in mentee_relations]

        serialized_mentees = UserSerializer(mentees, many=True).data
        
        # Attach Slack URLs to each mentee
        for mentee_data in serialized_mentees:
            mentee_id = mentee_data.get('id')
            slack_user = SlackUser.objects.filter(ep_user_id=mentee_id).first()
            if slack_user:
                slack_url = f"{settings.SLACK_BASE_URL}{slack_user.slack_user_id}"
            else:
                slack_url = None
            mentee_data['slack_url'] = slack_url

        return Response({"mentees": serialized_mentees}, status=status.HTTP_200_OK)

    @swagger_auto_schema(
        operation_description="Get the mentor of a given mentee. If no ID is passed, defaults to the logged-in user.",
        manual_parameters=[
            openapi.Parameter('user_id', openapi.IN_QUERY, description="Mentees User ID", type=openapi.TYPE_INTEGER, required=False)
        ]
    )
    @action(detail=False, methods=['get'], url_path='mentor', permission_classes=[IsAuthenticated])
    def get_mentor_for_mentee(self, request):
        user_id = request.query_params.get('user_id') or request.user.id

        mentor_relation = services.get_mentor_for_mentee(user_id)
        if not mentor_relation:
            return Response({"message": "No mentor found."}, status=status.HTTP_404_NOT_FOUND)

        mentor = mentor_relation.mentor
        # Retrieve Slack user ID for the mentor
        slack_user = SlackUser.objects.filter(ep_user_id=mentor.id).first()
        if slack_user:
            slack_url = f"{settings.SLACK_BASE_URL}{slack_user.slack_user_id}"
        else:
            slack_url = None
        serialized_mentor = UserSerializer(mentor).data
        serialized_mentor['slack_url'] = slack_url
        return Response({"mentor": serialized_mentor}, status=status.HTTP_200_OK)
    
    @swagger_auto_schema(
        operation_description="Get mentees courses.",
        manual_parameters=[
            openapi.Parameter('user_id', openapi.IN_QUERY, description="Mentees User ID", type=openapi.TYPE_INTEGER, required=False)
        ]
    )
    @action(detail=False, methods=['get'], url_path='mentees/courses/assigned', permission_classes=[IsAuthenticated, IsAdminSuperAdminMentor])
    def get_mentees_courses_assigned(self, request):
        """
        Get all login user's mentees' courses if Mentees ID is not provided.
        """
        user_id = request.query_params.get('user_id', None)
        course_list = []

        if not user_id:
            mentees = services.get_mentees_for_mentor(request.user.id)
            for mentee in mentees:
                mentee = mentee.mentee
                assigned_courses = CourseAssignment.objects.filter(user=mentee)

                for assignment in assigned_courses:
                    serialized = UserAssignedCourseSerializer(assignment, context={'user_id': mentee}).data
                    serialized["assigned_to"] = mentee.name
                    course_list.append(serialized)
        else:
            mentee = Users.objects.get(id=user_id)
            assigned_courses = CourseAssignment.objects.filter(user=mentee)

            for assignment in assigned_courses:
                serialized = UserAssignedCourseSerializer(assignment, context={'user_id': mentee}).data
                serialized["assigned_to"] = mentee.name
                course_list.append(serialized)

        return Response({"courses": course_list}, status=status.HTTP_200_OK)
    
    @swagger_auto_schema(
        operation_description="Get mentees' todo items.",
        manual_parameters=[
            openapi.Parameter('user_id', openapi.IN_QUERY, description="Mentees User ID", type=openapi.TYPE_INTEGER, required=False)
        ]
    )
    @action(detail=False, methods=['get'], url_path='mentees/todos', permission_classes=[IsAuthenticated, IsAdminSuperAdminMentor])
    def get_mentees_todo(self, request):
        """
        Get all login user's mentees' todo.
        """
        user_id = request.query_params.get('user_id', None)
        todo_list = []

        if not user_id:
            mentees = services.get_mentees_for_mentor(request.user.id)
            if mentees is None:
                return Response({"message": "No mentees found."}, status=status.HTTP_404_NOT_FOUND)
            else:
                for mentee in mentees:
                    mentee = mentee.mentee
                    assignments = get_assigned_todos(mentee.id)
                    serializer = ToDoAssignmentOutputSerializer(assignments, many=True)
                    if serializer.data:  
                        todo_list.append(serializer.data)
        else:
            mentee = Users.objects.get(id=user_id)                  # @TODO: Need to check if user is an mentee or not
            assignments = get_assigned_todos(mentee.id)
            serializer = ToDoAssignmentOutputSerializer(assignments, many=True)
            if serializer.data:
                todo_list.append(serializer.data)

        return Response({"Todos": todo_list}, status=status.HTTP_200_OK)