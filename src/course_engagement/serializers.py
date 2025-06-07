from rest_framework import serializers

from course.serializers import TopicSerializer
from .models import CourseAssignment, UserCourseProgress, UserSectionProgress, UserTopicProgress
from course.models import Course, Section, SectionTopic, Topic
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
        fields = ['id', 'course', 'user', 'assigned_at']
        read_only_fields = ['id', 'assigned_at']

    def to_representation(self, instance):
        print(instance.course.description)
        representation = super().to_representation(instance)
        representation['user'] = instance.user.name if instance.user else None

        representation['course'] = {
            'id': instance.course.id,
            'title': instance.course.title,
            'description': instance.course.description,
            'image': instance.course.image.url if instance.course.image else None
        }
        return representation
    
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

    def get_topics(self, section):
        user = self.context['user']
        course = self.context['course']
        progress = UserCourseProgress.objects.filter(user=user, course=course).first()

        visible_topics = []
        topics_in_section = SectionTopic.objects.filter(section=section).order_by('order')

        for st in topics_in_section:
            topic = st.topic
            # Show topic if it is current or completed (can be expanded based on your model)
            if topic == progress.current_topic or self.is_topic_completed(user, topic):
                visible_topics.append(TopicSerializer(topic).data)

        return visible_topics

    def is_topic_completed(self, user, topic):
        # Add your logic here if you have a model that tracks completed topics per user
        return False  # Placeholder