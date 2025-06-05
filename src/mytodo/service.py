from .models import ToDo, ToDoAssignment
from datetime import datetime
from django.db.models import Case, When, Value, IntegerField


def get_todos(user, created_by_me=False):
    """Retrieve ToDos based on user role and optional filter."""
    if created_by_me:
        return ToDo.objects.filter(created_by=user)
    
    elif user.role in ['Admin', 'Super Admin']:
        return ToDo.objects.all()

    return ToDo.objects.filter(created_by=user)


def update_todo(todo, data):
    """Update an existing ToDo item."""
    for field, value in data.items():
        setattr(todo, field, value)
    todo.save()
    return todo

def get_todo_assignments(assigned_to_me=None):
    """Retrieve all ToDo assignments."""
    if assigned_to_me:
        return ToDoAssignment.objects.filter( self_assigned=False ).prefetch_related('todo', 'user', 'assigned_by')
    return ToDoAssignment.objects.prefetch_related('todo', 'user', 'assigned_by').all()

def get_assigned_todos(user_id):
    """
    Retrieve ToDo assignments for a given user ID or Login User.
    """
    return ToDoAssignment.objects.filter(user_id=user_id).prefetch_related('todo', 'assigned_by', 'todo__created_by').annotate(
        #  Prioritization:
        #          0 → non-self-assigned & (in_progress or need_clarity)
        #           1 → self-assigned & (in_progress or need_clarity)
        #           2 → any completed
        priority=Case(
            When(self_assigned=False, benchmark__in=['in_progress', 'need_clarity'], then=Value(0)),
            When(self_assigned=True, benchmark__in=['in_progress', 'need_clarity'], then=Value(1)),
            When(benchmark='completed', then=Value(2)),
            output_field=IntegerField()
        )
    ).order_by('priority', '-assigned_at')

def create_todo_assignment(data):
    """Create a new ToDo assignment."""
    return ToDoAssignment.objects.create(**data)

def update_todo_assignment(assignment, data):
    """Update an existing ToDo assignment."""
    for field, value in data.items():
        setattr(assignment, field, value)
    assignment.save()
    return assignment

def delete_todo_assignment(assignment):
    """Delete a ToDo assignment."""
    assignment.delete()

def extract_date_from_datetime(datetime_obj):
    """
    Extracts the date part from a datetime object.
    """
    if isinstance(datetime_obj, datetime):
        return datetime_obj.date()
    return datetime_obj
