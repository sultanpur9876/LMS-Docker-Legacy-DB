from rest_framework.permissions import BasePermission
from course_engagement.models import CourseAssignment
from mentorship.models import MentorMentee
from rest_framework.exceptions import PermissionDenied

class CanAssignCoursePermission(BasePermission):
    """
    Check if the user has permission to assign a course to another user.
    """
    def has_permission(self, request, view):
        if request.user.role in ['Admin', 'Super Admin']:
            return True
        
        elif request.user.role == 'Mentor':
            # Mentors can assign courses to their mentees only
            user_ids = request.data.get('users')
            for user_id in user_ids:
                target_user_id = user_id                    
                if target_user_id:
                    return MentorMentee.objects.filter(mentor=request.user, mentee_id=target_user_id).exists()
        else:
            return False

class CanViewAssignedCoursesPermission(BasePermission):
    """
    Check if the user has permission to view assigned courses.
    """
    def has_permission(self, request, view):
        if request.user.role in ['Admin', 'Super Admin']:
            return True
        
        elif request.user.role == 'Mentor':
            # Mentors can view assigned courses of their mentees
            user_id = request.query_params.get('user_id')
            if user_id:
                return MentorMentee.objects.filter(mentor=request.user, mentee_id=user_id).exists()
            return True
        
        else:
            if request.query_params.get('user_id') and (request.query_params.get('user_id') == request.user.id):
                return True
            elif not request.query_params.get('user_id'):
                return True
            else:
                return False

class IsCourseAssignedPermission(BasePermission):
    """
    Check if the user has permission to view their assigned courses.
    """
    def has_permission(self, request, view):
        user_id = request.data.get('user_id', request.user.id)  
        course_id = request.data.get('course_id')
        print(f"Checking course assignment for user_id: {user_id}, course_id: {course_id}")
        if CourseAssignment.objects.filter(user_id=user_id, course_id=course_id).exists():
            return True
        
        raise PermissionDenied(detail="Course not assigned to user.")
