from django.db import models
from django.contrib.auth.models import Group

class RoleUser(models.Model):
    ep_user_id = models.IntegerField(unique=True)
    group = models.ForeignKey(Group, on_delete=models.CASCADE)

    class Meta:
        db_table = 'role_user' 

    def __str__(self):
        return f"User {self.ep_user_id} - {self.group.name}"
