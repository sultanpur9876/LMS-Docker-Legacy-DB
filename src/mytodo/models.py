from django.db import models
from user.models import Users

class ToDo(models.Model):
    DURATION_UNIT_CHOICES = [
        ('hours', 'Hours'),
        ('weeks', 'Weeks'),
        ('days', 'Days'),
        ('months', 'Months'),
    ]
    task_name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    created_by = models.ForeignKey(Users, related_name='created_tasks', on_delete=models.DO_NOTHING, db_constraint=False)
    external_link = models.URLField(blank=True, null=True)   
    duration = models.PositiveIntegerField(default=0)
    duration_unit = models.CharField(max_length=10, choices=DURATION_UNIT_CHOICES, default='hours')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'todos'
        ordering = ['-created_at']

    def __str__(self):
        return self.task_name

class ToDoAssignment(models.Model):
    STATUS_CHOICES = [
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('need_clarity', 'Need More Clarity'),
    ]

    todo = models.ForeignKey(ToDo, on_delete=models.CASCADE)
    user = models.ForeignKey(Users,related_name='todo_assignments', on_delete=models.DO_NOTHING, db_constraint=False)    
    assigned_by = models.ForeignKey(Users, null=True, blank=True, related_name='assigned_tasks', on_delete=models.DO_NOTHING, db_constraint=False)    
    assigned_at = models.DateTimeField(auto_now_add=True)
    benchmark = models.CharField(max_length=20, choices=STATUS_CHOICES, null=True, blank=True)
    self_assigned = models.BooleanField(default=False)

    class Meta:
        db_table = 'todos_assignments'
        unique_together = ('todo', 'user_id')

    def __str__(self):
        return f"{self.todo.task_name} -> User ID {self.user_id} ({self.get_benchmark_display()})"
