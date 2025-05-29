from django.db import models

from user.models import Domains, Users


class Tag(models.Model):
    name = models.CharField(max_length=100)

    class Meta:
        db_table = 'tags'
    def __str__(self):
        return self.name


class Course(models.Model):
    LEVEL_CHOICES = [
    ('all', 'All levels'),
    ('beginner', 'Beginner'),
    ('intermediate', 'Intermediate'),
    ('advanced', 'Advanced'),
    ]

    DURATION_UNIT_CHOICES = [
        ('weeks', 'Weeks'),
        ('days', 'Days'),
        ('months', 'Months'),
    ]

    title = models.CharField(max_length=255)
    image = models.ImageField(upload_to='course/images/', null=True, blank=True)
    description = models.TextField(blank=True, null=True)

    level = models.CharField(max_length=20, choices=LEVEL_CHOICES, default='all')
    duration = models.PositiveIntegerField(default=0)
    duration_unit = models.CharField(max_length=10, choices=DURATION_UNIT_CHOICES, default='weeks')
    self_paced = models.BooleanField(default=False)

    retake_limit = models.PositiveIntegerField(default=0)
    block_on_expiry = models.BooleanField(default=True)
    show_finish_button_before_passing = models.BooleanField(default=False)

    external_link = models.URLField(blank=True, null=True)
    created_by = models.ForeignKey(Users, related_name='created_courses', on_delete=models.DO_NOTHING, db_constraint=False) 
    domain = models.ForeignKey(Domains, related_name='courses', on_delete=models.SET_NULL, blank=True, null=True, db_constraint=False)
    tags = models.ManyToManyField(Tag, related_name='courses', blank=True)

    is_draft = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)



    class Meta:
        db_table = 'courses'

    def __str__(self):
        return self.title

class Section(models.Model):
    title = models.CharField(max_length=255)
    courses = models.ManyToManyField(Course, through='CourseSection', related_name='sections') 
    topics = models.ManyToManyField('Topic', through='SectionTopic', related_name='sections')
    is_draft = models.BooleanField(default=True)

    class Meta:
        db_table = 'sections'

    def __str__(self):
        return self.title


class Topic(models.Model):
    title = models.CharField(max_length=255)
    content = models.TextField(blank=True, null=True)
    attach_link = models.URLField(blank=True, null=True)
    upload_resource_url = models.URLField(blank=True, null=True)
    browse_resources_from = models.ForeignKey(
        Course, on_delete=models.SET_NULL, blank=True, null=True,
        related_name='browsed_topics', db_constraint=False
    )

    is_mandatory = models.BooleanField(default=False)
    proceed_on_grade = models.BooleanField(default=False)
    ai_powered_quiz_enabled = models.BooleanField(default=False)

    is_draft = models.BooleanField(default=True)

    class Meta:
        db_table = 'topics'

    def __str__(self):
        return self.title

class TopicPointPerson(models.Model):
    topic = models.ForeignKey(Topic, on_delete=models.CASCADE)
    user = models.ForeignKey(Users, related_name='point_person_topics', on_delete=models.DO_NOTHING, db_constraint=False)

    class Meta:
        db_table = 'topic_point_persons'
        unique_together = ('topic', 'user_id')

    def __str__(self):
        return f"Topic ID {self.topic_id} ↔ User ID {self.user_id}"
class SectionTopic(models.Model):
    section = models.ForeignKey(Section, on_delete=models.CASCADE)
    topic = models.ForeignKey(Topic, on_delete=models.CASCADE)

    class Meta:
        db_table = 'section_topics'
        unique_together = ('section', 'topic')

    def __str__(self):
        return f"{self.section.title} → {self.topic.title})"


class CourseSection(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    section = models.ForeignKey(Section, on_delete=models.CASCADE)

    class Meta:
        db_table = 'course_sections'
        unique_together = ('course', 'section')

    def __str__(self):
        return f"{self.course.title} → {self.section.title}"
