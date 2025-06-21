from rest_framework import serializers
from user.models import Users
from .models import MentorMentee

class MentorMenteeSerializer(serializers.ModelSerializer):
    class Meta:
        model = MentorMentee
        fields = ['id', 'mentor', 'mentee', 'created_at']


class MentorMenteeSchemaSerializer(serializers.Serializer):
    mentor = serializers.PrimaryKeyRelatedField(queryset=Users.active.all(),
            error_messages={'does_not_exist': 'User does not exist.',   'invalid': 'Invalid user ID.'}) 
      
    mentees = serializers.ListField(
        child=serializers.IntegerField(), allow_empty=False
    )

    def validate_mentor(self, value):
        group_names = ['Mentor', 'Admin', 'Super Admin']

        if value.role not in group_names:
            raise serializers.ValidationError('User is not a Mentor.')
        return value

    def validate_mentees(self, mentee_ids):
        forbidden_roles = {'Super Admin', 'Admin', 'Mentor'}
        mentees = Users.active.filter(id__in=mentee_ids)
        id_to_role = {u.name: u.role for u in mentees}
        invalid_mentees = [
            f"User {u_name} Cannot be a mentee"
            for u_name, role in id_to_role.items()
            if role in forbidden_roles
        ]
        if invalid_mentees:
            raise serializers.ValidationError(invalid_mentees)

        return mentee_ids

class MentorMenteeListSerializer(serializers.Serializer):
    mentor_mentees = MentorMenteeSchemaSerializer(many=True)

