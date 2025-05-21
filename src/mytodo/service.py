from .models import ToDo, ToDoAssignment


def get_todos(user):
    """Retrieve all ToDo items."""
    if user.role not in ['Admin', 'Super Admin']:
        return ToDo.objects.filter(created_by=user)
    return ToDo.objects.all()

def update_todo(todo, data):
    """Update an existing ToDo item."""
    for field, value in data.items():
        setattr(todo, field, value)
    todo.save()
    return todo

def get_todo_assignments():
    """Retrieve all ToDo assignments."""
    return ToDoAssignment.objects.prefetch_related('todo', 'user', 'assigned_by').all()

def get_assigned_todos(user_id):
    """
    Retrieve ToDo assignments for a given user ID.
    """
    return ToDoAssignment.objects.filter(user_id=user_id).prefetch_related('todo', 'assigned_by', 'todo__created_by')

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
