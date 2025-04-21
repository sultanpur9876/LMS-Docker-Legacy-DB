from rest_framework import serializers
from .models import Users

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = Users
        fields = ['id', 'name', 'email', 'role', 'image']
        
class EmailInputSerializer(serializers.Serializer):
    email = serializers.EmailField()

class UserListSerializer(serializers.ModelSerializer):
    domain = serializers.CharField(source='domain.name', read_only=True)
    designation = serializers.CharField(source='designation.name', read_only=True)
    class Meta:
        model = Users
        fields = ['id', 'name', 'email', 'location', 'doj', 'domain', 'designation', 'role', 'image']