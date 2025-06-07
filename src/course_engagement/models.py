from datetime import timezone
from django.db import models
from course.models import Course, Section, Topic
from user.models import Users


class CourseAssignment(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='assignments')
    user = models.ForeignKey(Users, on_delete=models.DO_NOTHING, db_constraint=False, related_name='assigned_courses')
    assigned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('course', 'user')
        db_table = 'course_assignments'

    def __str__(self):
        return f"{self.course.title} assigned to {self.user.name}"

class UserCourseProgress(models.Model):
    user = models.ForeignKey(Users, on_delete=models.DO_NOTHING, related_name='course_progress', db_constraint=False)
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='user_progress')

    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    progress_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    is_completed = models.BooleanField(default=False)

    current_section = models.ForeignKey(Section, null=True, blank=True, on_delete=models.SET_NULL)
    current_topic = models.ForeignKey(Topic, null=True, blank=True, on_delete=models.SET_NULL)

    attempts = models.PositiveIntegerField(default=0)
    passed = models.BooleanField(default=False)

    class Meta:
        unique_together = ('user', 'course')
        db_table = 'user_course_progress'

class UserSectionProgress(models.Model):
    user = models.ForeignKey(Users, on_delete=models.DO_NOTHING, related_name='section_progress', db_constraint=False)
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    section = models.ForeignKey(Section, on_delete=models.CASCADE)

    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    progress_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    is_completed = models.BooleanField(default=False)

    last_accessed = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('user', 'section')
        db_table = 'user_section_progress'

class UserTopicProgress(models.Model):
    user = models.ForeignKey(Users, on_delete=models.DO_NOTHING, related_name='topic_progress', db_constraint=False)
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    section = models.ForeignKey(Section, on_delete=models.CASCADE)
    topic = models.ForeignKey(Topic, on_delete=models.CASCADE)

    marked_by_user = models.BooleanField(default=False)
    marked_by_user_at = models.DateTimeField(null=True, blank=True)

    marked_by_point_person = models.BooleanField(default=False)
    marked_by_point_person_at = models.DateTimeField(null=True, blank=True)
    marked_by = models.ForeignKey(
        Users, null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False,
        related_name='marked_topic_completions',
        help_text="Admin or Point Person who marked it complete"
    )

    is_completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)
    last_accessed = models.DateTimeField(auto_now=True)

    score = models.FloatField(null=True, blank=True)

    class Meta:
        unique_together = ('user', 'topic')
        db_table = 'user_topic_progress'

    def update_completion_status(self):
        if self.marked_by_user and self.marked_by_point_person:
            self.is_completed = True
            self.completed_at = timezone.now()
        else:
            self.is_completed = False
            self.completed_at = None
        self.save()
