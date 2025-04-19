from rest_framework import serializers
from .models import Users

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = Users
        fields = ['id', 'name', 'email', 'role', 'image']
        
class EmailInputSerializer(serializers.Serializer):
    email = serializers.EmailField()