from rest_framework.permissions import BasePermission

from mentorship.models import MentorMentee
from user.models import Users

class CanUpdateToDoPermission(BasePermission):
    """
    Custom permission to allow employees, mentors, and admins to update ToDo items based on their roles.
    """

    def has_object_permission(self, request, view, obj):
        user = request.user

        # Super admin or admin can update all ToDo items
        if user.role in ['Admin', 'Super Admin']:
            return True

        # Mentor can update their own ToDo items and their mentees' ToDo items
        elif user.role == 'Mentor':
            return obj.created_by == user or obj.created_by in user.mentees.all()

        # Employee can only update their own ToDo items
        else:
            return obj.created_by == user
        
class CanViewUserToDos(BasePermission):
    """
    Custom permission to allow:
    - Admins/SuperAdmins to view any user's ToDos
    - Mentors to view their mentees' ToDos
    - All others to only view their own ToDos
    """
    def has_permission(self, request, view):
        target_user_id = request.query_params.get('user_id')
        logged_in_user = request.user

        # Check if user is Admin or Super Admin
        if logged_in_user.role in ['Admin', 'Super Admin']:
            return True

        elif logged_in_user.role == 'Mentor':
            if target_user_id:
                return MentorMentee.objects.filter(mentor=logged_in_user, mentee_id=target_user_id).exists()

            return True

        # If no user_id provided, it's their own todos — always allowed
        elif not target_user_id or str(logged_in_user.id) == str(target_user_id):
            return True

class CanUpdateBenchmark(BasePermission):
    """
    Allows update only if the user is assigned the ToDo or is the creator.
    """

    def has_object_permission(self, request, view, obj):
        user = request.user
        # Check if the current user is the assignee or the creator of the ToDo
        if user.role in ['Admin', 'Super Admin']:
            return True
        
        return obj.user == user or obj.todo.created_by == user
        