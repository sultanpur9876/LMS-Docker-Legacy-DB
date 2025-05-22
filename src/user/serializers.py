from rest_framework import serializers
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
    class Meta:
        model = Users
        fields = ['id', 'name', 'email', 'location', 'doj', 'domain', 'designation', 'role', 'image']

class DomainSerializer(serializers.ModelSerializer):
    class Meta:
        model = Domains
        fields = ['id', 'name']

class DesignationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Designations
        fields = ['id', 'name']