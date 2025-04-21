from rest_framework import serializers
from django.contrib.auth.models import Group
from .models import RoleUser

class RoleAssignmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = RoleUser
        fields = ['ep_user_id', 'group']

class RoleDetailSerializer(serializers.ModelSerializer):
    group_name = serializers.CharField(source='group.name', read_only=True)

    class Meta:
        model = RoleUser
        fields = ['ep_user_id', 'group_name']
