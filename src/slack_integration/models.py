from django.db import models

from user.models import Users

class SlackUser(models.Model):
    ep_user_id =  models.ForeignKey(Users, related_name='slack_users', on_delete=models.DO_NOTHING, db_constraint=False) 
    slack_user_id = models.CharField(max_length=64, unique=True)

    class Meta:
        db_table = 'slack_user'
        
    def __str__(self):
        return f"{self.ep_user} -> {self.slack_user_id}"