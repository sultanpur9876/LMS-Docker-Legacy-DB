from rest_framework import serializers
from django.contrib.auth.models import Group
from .models import RoleUser

class RoleAssignmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = RoleUser
        fields = ['ep_user_id', 'group']

    def validate(self, data):
        # Ensure only one role per user
        if RoleUser.objects.filter(ep_user_id=data['ep_user_id']).exclude(id=self.instance.id if self.instance else None).exists():
            raise serializers.ValidationError("This user already has a role assigned.")
        return data


class RoleDetailSerializer(serializers.ModelSerializer):
    group_name = serializers.CharField(source='group.name', read_only=True)

    class Meta:
        model = RoleUser
        fields = ['ep_user_id', 'group_name']
