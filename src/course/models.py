from django.db import models

from user.models import Domains, Users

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
    tags = models.ManyToManyField('Tag', related_name='courses', blank=True)

    is_draft = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)



    class Meta:
        db_table = 'courses'

    def __str__(self):
        return self.title

class Tag(models.Model):
    name = models.CharField(max_length=100)

    class Meta:
        db_table = 'tags'
    def __str__(self):
        return self.name
