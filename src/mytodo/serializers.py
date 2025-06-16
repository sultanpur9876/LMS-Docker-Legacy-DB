from rest_framework import serializers
from .models import ToDo, ToDoAssignment
from user.models import Users

class ToDoSerializer(serializers.ModelSerializer):
    created_by = serializers.StringRelatedField(read_only=True)
    due_date = serializers.DateField(allow_null=True, required=False)
    created_at = serializers.SerializerMethodField()

    def to_internal_value(self, data):
        if data.get("due_date") == "":
            data["due_date"] = None
        return super().to_internal_value(data)

    def get_created_at(self, obj):
        from .service import extract_date_from_datetime
        return extract_date_from_datetime(obj.created_at)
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
    todo_id = serializers.PrimaryKeyRelatedField(source='todo.id', read_only=True)
    task_name = serializers.CharField(source='todo.task_name')
    description = serializers.CharField(source='todo.description')
    created_by = serializers.StringRelatedField(read_only=True)
    created_at = serializers.SerializerMethodField()
    assigned_at = serializers.SerializerMethodField()
    due_date = serializers.DateField(source='todo.due_date')
    assigned_by = serializers.StringRelatedField(read_only=True)

    def get_created_at(self, obj):
        from .service import extract_date_from_datetime
        return extract_date_from_datetime(obj.todo.created_at)
    
    def get_assigned_at(self, obj):
        from .service import extract_date_from_datetime
        return extract_date_from_datetime(obj.assigned_at)
    class Meta:
        model = ToDoAssignment
        fields = ['id', 'todo_id','task_name', 'description', 'created_by', 'self_assigned',
                  'created_at', 'due_date', 'benchmark', 'assigned_by', 'assigned_at']
        
class ToDoAssignmentUpdateBenchmarkSerializer(serializers.ModelSerializer):
    class Meta:
        model = ToDoAssignment
        fields = ['benchmark']
        
class BulkToDoAssignmentSerializer(serializers.Serializer):
    todo = serializers.PrimaryKeyRelatedField(queryset=ToDo.objects.all(), required=True)
    users = serializers.PrimaryKeyRelatedField(queryset=Users.active.all(), many=True)

    def validate_users(self, value):
        if not value:
            raise serializers.ValidationError("Please select a user.")
        return value

class ToDoCreateAndAssignSerializer(serializers.ModelSerializer):
    assign_to_user_id = serializers.IntegerField(write_only=True)
    class Meta:
        model = ToDo
        fields = ['task_name', 'description', 'due_date', 'external_link', 'assign_to_user_id']

    def validate_assigned_user_id(self, value):
        if not Users.active.filter(id=value).exists():
            raise serializers.ValidationError("Assigned user does not exist or is inactive.")
        return value