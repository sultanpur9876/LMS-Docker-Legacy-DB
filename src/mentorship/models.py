from django.db import models
from user.models import Users 

class MentorMentee(models.Model):
    mentor = models.ForeignKey(Users, related_name='mentees', on_delete=models.DO_NOTHING, db_constraint=False)
    mentee = models.ForeignKey(Users, related_name='mentors', on_delete=models.DO_NOTHING, db_constraint=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'mentor_mentee_relationship'
        unique_together = ('mentor', 'mentee')
        indexes = [
            models.Index(fields=['mentor']),
            models.Index(fields=['mentee']),
            models.Index(fields=['mentor', 'mentee'])
        ]

    def get_mentee_names(self):
        return [mentee.name for mentee in self.mentor.mentees.all()]
    
    def get_mentor_name(self):
        return self.mentee.mentors.first().name if self.mentee.mentors.exists() else None

    def __str__(self):
        return f"{self.mentor.name} mentors {self.mentee.name}"
