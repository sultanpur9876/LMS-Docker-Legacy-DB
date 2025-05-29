from rest_framework import serializers
from .models import Course, Tag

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
