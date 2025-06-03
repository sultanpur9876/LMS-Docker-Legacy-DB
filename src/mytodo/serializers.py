from rest_framework import serializers
from .models import ToDo, ToDoAssignment
from user.models import Users

class ToDoSerializer(serializers.ModelSerializer):
    created_by = serializers.StringRelatedField(read_only=True)
    class Meta:
        model = ToDo
        fields = '__all__'
        read_only_fields = ['created_by', 'created_at']

class ToDoAssignmentSerializer(serializers.ModelSerializer):
    assigned_by = serializers.StringRelatedField(read_only=True)
    class Meta:
        model = ToDoAssignment
        fields = '__all__'
        read_only_fields = ['assigned_by', 'assigned_at']

class ToDoAssignmentOutputSerializer(serializers.ModelSerializer):
    task_name = serializers.CharField(source='todo.task_name')
    description = serializers.CharField(source='todo.description')
    created_by = serializers.StringRelatedField(read_only=True)
    created_at = serializers.DateTimeField(source='todo.created_at')
    due_date = serializers.DateField(source='todo.due_date')
    assigned_by = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = ToDoAssignment
        fields = ['id', 'task_name', 'description', 'created_by', 'self_assigned',
                  'created_at', 'due_date', 'benchmark', 'assigned_by']
        
class ToDoAssignmentUpdateBenchmarkSerializer(serializers.ModelSerializer):
    class Meta:
        model = ToDoAssignment
        fields = ['benchmark']
        