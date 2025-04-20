from rest_framework import serializers
from .models import MentorMentee

class MentorMenteeSerializer(serializers.ModelSerializer):
    class Meta:
        model = MentorMentee
        fields = ['id', 'mentor', 'mentee', 'created_at']


class MentorMenteeSchemaSerializer(serializers.Serializer):
    mentor = serializers.IntegerField()
    mentees = serializers.ListField(
        child=serializers.IntegerField(), allow_empty=False
    )

class MentorMenteeListSerializer(serializers.Serializer):
    mentor_mentees = MentorMenteeSchemaSerializer(many=True)

