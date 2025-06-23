from rest_framework import viewsets, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from rest_framework.decorators import action
from mytodo.permissions import CanUpdateBenchmark, CanUpdateToDoPermission, CanViewUserToDos
from role.permissions import IsAdminSuperAdminMentor
from user.models import Users
from user.serializers import UserListSerializer
from .models import ToDo, ToDoAssignment
from .serializers import BulkToDoAssignmentSerializer, ToDoAssignmentOutputSerializer, ToDoAssignmentUpdateBenchmarkSerializer, ToDoCreateAndAssignSerializer, ToDoSerializer
from user.authentication import CustomJWTAuthentication
from .service import get_assigned_todos, get_todos, update_todo, delete_todo_assignment
from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from utils import BENCHMARK_COLORS


class ToDoViewSet(viewsets.ViewSet):
    """
    API for managing ToDo items.
    """
    authentication_classes = [CustomJWTAuthentication]
    @swagger_auto_schema(
        manual_parameters=[
            openapi.Parameter('created_by_me', openapi.IN_QUERY, type=openapi.TYPE_BOOLEAN, required=False)
        ]
    )
    @action(detail=False, methods=['get'], url_path='list', permission_classes=[IsAuthenticated])
    def list_todos(self, request):
        """
        List ToDo items.
        - Admins/Super Admins: see all ToDos.
        - Employees and Mentors:
            - if 'created_by_me=true' -> only ToDos created by the user
            - else -> ToDos created by or assigned to them
        """
        created_by_me = request.query_params.get('created_by_me', '').lower() == 'true'
        todos = get_todos(request.user, created_by_me=created_by_me)
        serializer = ToDoSerializer(todos, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
    
    @swagger_auto_schema(
        method='post',
        request_body=ToDoSerializer,
        operation_summary="Create a new ToDo item",
        responses={200: openapi.Response(description="Todo Created successfully"), 400: "Validation error"},
    )
    @action(detail=False, methods=['post'], url_path='create',  permission_classes=[IsAuthenticated])
    def create_todo(self, request):
        """
        Create a new ToDo item.
        """
        serializer = ToDoSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        todo = serializer.save(created_by=request.user) 
        
        # Auto-assign if creator is an employee
        if request.user.role not in ["Super Admin", "Admin", "Mentor"]:
            if not ToDoAssignment.objects.filter(todo=todo, user=request.user).exists():
                ToDoAssignment.objects.create(
                    todo=todo,
                    user=request.user,
                    self_assigned=True
                )
        return Response(ToDoSerializer(todo).data, status=status.HTTP_201_CREATED)

    @swagger_auto_schema(
        method='put',
        request_body=ToDoSerializer,
        operation_summary="Update an existing ToDo item",
        responses={200: openapi.Response(description="ToDo updated successfully"), 400: "Validation error"},
    )
    @action(detail=True, methods=['put'], url_path='update', permission_classes=[IsAuthenticated, CanUpdateToDoPermission])
    def update_todo(self, request, pk=None):
        """
        Update an existing ToDo item.
        """
        todo = get_object_or_404(ToDo, pk=pk)
        self.check_object_permissions(request, todo)

        serializer = ToDoSerializer(todo, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        updated_todo = update_todo(todo, serializer.validated_data)
        return Response(ToDoSerializer(updated_todo).data, status=status.HTTP_200_OK)

    @action(detail=True, methods=['delete'], url_path='delete', permission_classes=[IsAuthenticated, CanUpdateToDoPermission])
    def delete_todo(self, request, pk=None):
        """
        Delete a ToDo item.
        """
        todo = get_object_or_404(ToDo, pk=pk)
        self.check_object_permissions(request, todo)

        response = todo.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    @swagger_auto_schema(
    method='get',
    operation_summary="List all users assigned to a specific ToDo",
    responses={200: openapi.Response(description="List of assigned users")}
    )
    @action(detail=True, methods=['get'], url_path='assigned-users', permission_classes=[IsAuthenticated])
    def assigned_users(self, request, pk=None):
        """
        List all users assigned to a specific ToDo item.
        """
        todo = get_object_or_404(ToDo, pk=pk)
        assignments = ToDoAssignment.objects.filter(todo=todo).prefetch_related('user')
        assigned_users = [assignment.user for assignment in assignments]

        # @TODO: Implement logic to filter mentees for mentor
        
        # if request.user.role == 'Mentor':      
        #     mentee_links = get_mentees_for_mentor(request.user.id)
        #     mentee_ids = {link.mentee_id for link in mentee_links}
        #     assigned_users = [user for user in assigned_users if user.id in mentee_ids]

        serializer = UserListSerializer(assigned_users, many=True)
        # Keep only id, name, image fields
        cleaned_data = [
            {key: user[key] for key in ['id', 'name', 'image'] if key in user}
            for user in serializer.data
        ]
        return Response(cleaned_data, status=status.HTTP_200_OK)

class ToDoAssignmentViewSet(viewsets.ViewSet):
    """
    API for managing ToDo assignments.
    """
    authentication_classes = [CustomJWTAuthentication]

    @swagger_auto_schema(
        method='get',
        operation_summary="List ToDo items assigned to a specific user.",
        manual_parameters=[
            openapi.Parameter('user_id', openapi.IN_QUERY, description="User ID", type=openapi.TYPE_INTEGER, required=False),
            openapi.Parameter('assigned_to_me', openapi.IN_QUERY, description="Only return non-self-assigned ToDos for current user", type=openapi.TYPE_BOOLEAN, required=False)
        ]
    )
    @action(detail=False, methods=['get'], url_path='assigned', permission_classes=[IsAuthenticated, CanViewUserToDos])
    def assigned_todos(self, request):
        """
        List ToDo items assigned to a specific user (via query param `user_id`) or
        to the current authenticated user. If `assigned_to_me=true` is provided, only
        return non-self-assigned ToDos for the logged-in user.
        """
        assigned_to_me = request.query_params.get('assigned_to_me', 'false').lower() == 'true'

        if assigned_to_me:
            user_id = request.user.id
            assignments = get_assigned_todos(user_id).filter(self_assigned=False)
        else:
            user_id = request.query_params.get('user_id', request.user.id)
            assignments = get_assigned_todos(user_id)

        serializer = ToDoAssignmentOutputSerializer(assignments, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


    @swagger_auto_schema(
        method='post',
        request_body=BulkToDoAssignmentSerializer,
        operation_summary="Assign a ToDo item to a multiple users",
        responses={200: openapi.Response(description="Todo Created successfully"), 400: "Validation error"},
    )
    @action(detail=False, methods=['post'], url_path='assignment', permission_classes=[IsAuthenticated])
    def create_assignment(self, request):
        """
        Create a new ToDo assignment.
        """
        serializer = BulkToDoAssignmentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        todo = serializer.validated_data['todo']
        users = serializer.validated_data['users']

        created_assignments = []
        already_assigned = []

        for user in users:
            if ToDoAssignment.objects.filter(todo=todo, user=user).exists():
                already_assigned.append(user.id)
                continue
            if user == request.user:
                # If the user is self-assigning, set self_assigned to True
                assignment = ToDoAssignment.objects.create(todo=todo, user=user, self_assigned=True, assigned_by=request.user)

            else:    
                assignment = ToDoAssignment.objects.create(todo=todo, user=user, assigned_by=request.user)
            created_assignments.append(assignment)


        return Response({
                            "message": "Assigned successfully.",
                            "already_assigned": already_assigned
                        }, status=status.HTTP_201_CREATED)

    
    @action(detail=True, methods=['delete'], url_path='assignment', permission_classes=[IsAuthenticated])
    def delete_assignment(self, request, pk=None):
        """
        Delete a ToDo assignment.
        """
        assignment = get_object_or_404(ToDoAssignment, pk=pk)
        delete_todo_assignment(assignment)
        return Response(status=status.HTTP_204_NO_CONTENT)

    @swagger_auto_schema(
        method='put',
        request_body=ToDoAssignmentUpdateBenchmarkSerializer,
        operation_summary="Update benchmark value for a specific ToDo assignment",
        responses={200: openapi.Response(description="Benchmark updated successfully"), 404: "Not Found"},
    )
    @action(detail=True, methods=['put'], url_path='update-benchmark', permission_classes=[IsAuthenticated, CanUpdateBenchmark])
    def update_benchmark(self, request, pk=None):
        """
        Update the benchmark value of a specific ToDo assignment.
        """
        assignment = get_object_or_404(ToDoAssignment, pk=pk)
        serializer = ToDoAssignmentUpdateBenchmarkSerializer(assignment, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        benchmark_color = BENCHMARK_COLORS[serializer.data['benchmark']]
        return Response({"banchmark":serializer.data['benchmark'], "color":benchmark_color}, status=status.HTTP_200_OK)
    
    @swagger_auto_schema(
    method='post',
    request_body=openapi.Schema(
        type=openapi.TYPE_OBJECT,
        required=['todo_id', 'user_id'],
        properties={
            'todo_id': openapi.Schema(type=openapi.TYPE_INTEGER, description='ID of the ToDo'),
            'user_id': openapi.Schema(type=openapi.TYPE_INTEGER, description='ID of the User to unassign'),
        },
    ),
    operation_summary="Unassign a single user from a ToDo item",
    responses={200: openapi.Response(description="User unassigned successfully"), 400: "Validation error"},
    )
    @action(detail=False, methods=['post'], url_path='unassignment', permission_classes=[IsAuthenticated])
    def unassign_user(self, request):
        """
        Unassign a specific user from a ToDo item.
        """
        todo_id = request.data.get("todo_id")
        user_id = request.data.get("user_id")

        if not todo_id or not user_id:
            return Response({"detail": "'todo_id' and 'user_id' are required."}, status=400)

        # Validate if todo_id and user_id are valid
        if not ToDo.objects.filter(id=todo_id).exists():
            return Response({"message": "Invalid 'todo_id'."}, status=400)

        if not Users.active.filter(id=user_id).exists():
            return Response({"message": "Invalid 'user_id'."}, status=400)

        deleted, _ = ToDoAssignment.objects.filter(todo_id=todo_id, user_id=user_id).delete()
        
        if deleted:
            return Response({"message": "User unassigned successfully."}, status=200)
        else:
            return Response({"message": "Something went wrong, try again later."}, status=404)
        
    @swagger_auto_schema(
        method='post',
        request_body=ToDoCreateAndAssignSerializer,
        operation_summary="Create a new ToDo and assign it to a user",
        responses={201: openapi.Response(description="ToDo created and assigned successfully"), 400: "Validation error"},
    )
    @action(detail=False, methods=['post'], url_path='create-and-assign', permission_classes=[IsAuthenticated, IsAdminSuperAdminMentor])
    def create_and_assign_todo(self, request):
        """
        Create a new ToDo item and assign it to a specified user.
        """

        # @TODO Add check: Mentor should assign Todo's to it's mentees only
         
        serializer = ToDoCreateAndAssignSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        assigned_user_id = serializer.validated_data.pop('assign_to_user_id')
        assigned_user = Users.active.get(id=assigned_user_id)

        todo = ToDo.objects.create(created_by=request.user, **serializer.validated_data)

        is_self_assigned = request.user.id == assigned_user_id

        ToDoAssignment.objects.create(
            todo=todo,
            user=assigned_user,
            assigned_by=request.user,
            self_assigned=is_self_assigned
        )

        return Response({
            "message": "ToDo created and assigned successfully.",
            "todo": ToDoSerializer(todo).data
        }, status=status.HTTP_201_CREATED)