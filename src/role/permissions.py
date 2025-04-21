from rest_framework.permissions import BasePermission
from django.contrib.auth.models import Group

class CanAssignRole(BasePermission):

    def has_permission(self, request, view):
        print(request.user.role)
        user_role = request.user.role

        target_role_id = request.data.get('role') 

        if not target_role_id:
            return False 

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
