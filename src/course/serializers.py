from rest_framework import serializers
from user.models import Users
from .models import Course, CourseSection, SectionTopic, Tag, Section, Topic, TopicPointPerson

class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ['id', 'name']

class CourseListSerializer(serializers.ModelSerializer):
    tags = serializers.StringRelatedField(many=True) 
    duration = serializers.SerializerMethodField()

    class Meta:
        model = Course
        fields = ['id','title', 'description', 'self_paced', 'duration', 'tags', 'domain', 'image', 'created_at', 'is_draft']

    def get_duration(self, obj):
        return f"{obj.duration} {obj.duration_unit}"

class CourseSerializer(serializers.ModelSerializer):
    tags = TagSerializer(many=True, read_only=True)
    tag_ids = serializers.PrimaryKeyRelatedField(
        queryset=Tag.objects.all(), many=True, write_only=True, source='tags'
    )
    created_by = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = Course
        fields = [
            'id', 'title', 'image', 'description', 'level', 'duration',
            'duration_unit', 'self_paced', 'retake_limit', 'block_on_expiry',
            'show_finish_button_before_passing', 'external_link',
            'created_by', 'domain', 'tags', 'tag_ids',
            'created_at', 'updated_at', 'is_draft'
        ]
        read_only_fields = ['created_at', 'updated_at']

class TopicInputSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(required=False)
    point_person_user_ids = serializers.ListField(
        child=serializers.IntegerField(), required=False
    )

    class Meta:
        model = Topic
        fields = [
            'id', 'title', 'content', 'attach_link',
            'upload_resource_url',
            'is_mandatory', 'proceed_on_grade', 'ai_powered_quiz_enabled', 'is_draft',
            'point_person_user_ids'
        ]


class TopicSerializer(serializers.ModelSerializer):
    class Meta:
        model = Topic
        fields = ['id', 'title', 'content', 'attach_link', 'upload_resource_url', 'is_mandatory', 'proceed_on_grade', 'ai_powered_quiz_enabled', 'is_draft']
class SectionInputSerializer(serializers.Serializer):
    id = serializers.IntegerField(required=False)
    title = serializers.CharField()
    is_draft = serializers.BooleanField()
    topics = TopicInputSerializer(many=True)

class SectionSerializer(serializers.ModelSerializer):
    topics = TopicSerializer(many=True)

    class Meta:
        model = Section
        fields = ['id','title', 'topics', 'is_draft']

