from rest_framework import serializers
from course_engagement.service import calculate_course_progress, no_of_Sections_completed, calculate_due_date
from .models import CourseAssignment
from course.models import Course, CourseSection, Section, SectionTopic, Topic
from user.models import Users


class CourseAssignmentSerializer(serializers.Serializer):
    course = serializers.PrimaryKeyRelatedField(
        queryset=Course.objects.all(),
        error_messages={'does_not_exist': 'Course not found.', 'invalid_pk': 'Invalid course ID.'}
    )
    users = serializers.ListField(
        child=serializers.PrimaryKeyRelatedField(
            queryset=Users.active.all(),
            error_messages={'does_not_exist': 'User not found.', 'invalid_pk': 'Invalid user ID.'}
        ),
        allow_empty=False
    )

    def validate(self, data):
        course = data['course']
        users = data['users']
        already_assigned = list(CourseAssignment.objects.filter(course=course, user__in=users).values_list('user_id', flat=True))
        if already_assigned:
            usernames = Users.active.filter(id__in=already_assigned).values_list('name', flat=True)
            raise serializers.ValidationError(f"Course already assigned to: {', '.join(usernames)}")
        return data

    def create(self, validated_data):
        course = validated_data['course']
        users = validated_data['users']
        assignments = []

        for user in users:
            assignment = CourseAssignment.objects.create(course=course, user=user)
            assignments.append(assignment)

        return assignments

class UserAssignedCourseSerializer(serializers.ModelSerializer):
    course = serializers.StringRelatedField()
    
    class Meta:
        model = CourseAssignment
        fields = ['course']

    def to_representation(self, instance):
        due_date = calculate_due_date(
            instance.assigned_at,
            instance.course.duration,
            instance.course.duration_unit
        )
        return {
            'id': instance.course.id,
            'title': instance.course.title,
            'description': instance.course.description,
            'duration': f"{instance.course.duration} {instance.course.duration_unit}",
            'self_paced': instance.course.self_paced,
            'tags': [tag.name for tag in instance.course.tags.all()],
            'image': instance.course.image.url if instance.course.image else None,
            'progress': calculate_course_progress(self.context['user_id'], instance.course.id),
            'sections_completed': no_of_Sections_completed(self.context['user_id'], instance.course.id),
            'due_on': due_date.strftime('%Y-%m-%d')
        }


class AssignedUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = CourseAssignment
        fields = ['user']

    def to_representation(self, instance):
        return {
            'id': instance.user.id,
            'name': instance.user.name,
            'image': instance.user.image
        }
        
class CourseStartSerializer(serializers.Serializer):
    course_id = serializers.PrimaryKeyRelatedField(
        queryset=Course.objects.all(),
        error_messages={'does_not_exist': 'Course not found.', 'invalid_pk': 'Invalid course ID.'}
    )
    user_id = serializers.PrimaryKeyRelatedField(
            queryset=Users.active.all(),
            error_messages={'does_not_exist': 'User not found.', 'invalid_pk': 'Invalid user ID.'}
        )    
    
class SectionWithTopicsSerializer(serializers.ModelSerializer):
    topics = serializers.SerializerMethodField()

    class Meta:
        model = Section
        fields = ['id', 'title', 'topics']
    
class MarkTopicCompletionSerializer(serializers.Serializer):
    user_id = serializers.PrimaryKeyRelatedField(
        queryset=Users.active.all(),
        error_messages={'does_not_exist': 'User not found.', 'invalid_pk': 'Invalid user ID.'}
    )
    course_id = serializers.PrimaryKeyRelatedField(
        queryset=Course.objects.all(),
        error_messages={'does_not_exist': 'Course not found.', 'invalid_pk': 'Invalid course ID.'}
    )
    section_id = serializers.PrimaryKeyRelatedField(
        queryset=Section.objects.all(),
        error_messages={'does_not_exist': 'Section not found.', 'invalid_pk': 'Invalid section ID.'}
    )
    topic_id = serializers.PrimaryKeyRelatedField(
        queryset=Topic.objects.all(),
        error_messages={'does_not_exist': 'Topic not found.', 'invalid_pk': 'Invalid topic ID.'}
    )

    def validate(self, data):
        topic = data['topic_id']
        section = data['section_id']
        course = data['course_id']
        if not SectionTopic.objects.filter(topic=topic, section=section).exists():
            raise serializers.ValidationError("Topic does not belong to any section.")
        if not CourseSection.objects.filter(course=course.id, section=section.id).exists():
            raise serializers.ValidationError("Section does not belong to the course.")
        return data
    
class MarkSectionCompletionSerializer(serializers.Serializer):
    user_id = serializers.PrimaryKeyRelatedField(queryset=Users.objects.all())
    course_id = serializers.PrimaryKeyRelatedField(queryset=Course.objects.all())
    section_id = serializers.PrimaryKeyRelatedField(queryset=Section.objects.all())
