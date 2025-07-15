from rest_framework import serializers
from course_engagement.models import CourseAssignment, UserCourseProgress
from .models import Designations, Domains, Users

class UserSerializer(serializers.ModelSerializer):
    designation = serializers.CharField(source='designation.name', read_only=True)
    class Meta:
        model = Users
        fields = ['id', 'name', 'email', 'role', 'designation', 'location', 'image', 'doj']
        
class EmailInputSerializer(serializers.Serializer):
    email = serializers.EmailField()

class UserListSerializer(serializers.ModelSerializer):
    domain = serializers.CharField(source='domain.name', read_only=True)
    designation = serializers.CharField(source='designation.name', read_only=True)
    assigned_courses = serializers.SerializerMethodField()
    pending_courses = serializers.SerializerMethodField()
    completed_courses = serializers.SerializerMethodField()

    class Meta:
        model = Users
        fields = ['id', 'name', 'email', 'location', 'doj', 'domain', 
                 'designation', 'role', 'image', 'assigned_courses',
                 'pending_courses', 'completed_courses']

    def get_assigned_courses(self, obj):
        
        return CourseAssignment.objects.filter(user=obj).count()

    def get_pending_courses(self, obj):
        assigned_course_ids = CourseAssignment.objects.filter(user=obj).values_list('course_id', flat=True)
        completed_course_ids = UserCourseProgress.objects.filter(
            is_completed=True
        ).values_list('course_id', flat=True)
        return len(set(assigned_course_ids) - set(completed_course_ids))

    def get_completed_courses(self, obj):
        return UserCourseProgress.objects.filter(
            user=obj,
            is_completed=True
        ).count()

class DomainSerializer(serializers.ModelSerializer):
    class Meta:
        model = Domains
        fields = ['id', 'name']

class DesignationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Designations
        fields = ['id', 'name']