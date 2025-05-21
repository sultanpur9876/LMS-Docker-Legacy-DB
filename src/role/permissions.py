from mentorship.models import MentorMentee
from rest_framework.permissions import BasePermission
from django.contrib.auth.models import Group

class CanAssignRole(BasePermission):

    def has_permission(self, request, view):
        user_role = request.user.role
        target_role_id = request.data.get('group') 

        if target_role_id not in  [None, "",0]:
            try:
                target_role = Group.objects.get(id=target_role_id).name
            except Group.DoesNotExist:
                return False 

        if user_role == 'Super Admin':
            return True

        if user_role == 'Admin' and target_role == 'Mentor':
            return True 
        
        return False
    
class IsSuperAdmin(BasePermission):
    def has_permission(self, request, view):
        return hasattr(request.user, 'role') and request.user.role == 'Super Admin'

class IsAdmin(BasePermission):
    def has_permission(self, request, view):
        return hasattr(request.user, 'role') and request.user.role == 'Admin'

class IsMentor(BasePermission):
    def has_permission(self, request, view):
        return hasattr(request.user, 'role') and request.user.role == 'Mentor'

class IsAdminSuperAdmin(BasePermission):
    def has_permission(self, request, view):
        return hasattr(request.user, 'role') and (request.user.role == 'Admin' or request.user.role == 'Super Admin')

class IsAdminSuperAdminMentor(BasePermission):
    def has_permission(self, request, view):
        return hasattr(request.user, 'role') and (request.user.role == 'Admin' or request.user.role == 'Super Admin' or request.user.role == 'Mentor')

class IsMentorOfUser(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        if getattr(user, 'role', None) in ['Admin', 'Super Admin']:
            return True

        if user.role == 'Mentor':               # For Mentors, check if they are assigned to the requested user
            user_id = view.kwargs.get('pk')
            if not user_id:
                return False
            return MentorMentee.objects.filter(mentor=user, mentee__id=user_id).exists()

        return False