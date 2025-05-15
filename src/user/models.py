# This is an auto-generated Django model module.
# You'll have to do the following manually to clean this up:
#   * Rearrange models' order
#   * Make sure each model has one field with primary_key=True
#   * Make sure each ForeignKey and OneToOneField has `on_delete` set to the desired behavior
#   * Remove `managed = False` lines if you wish to allow Django to create, modify, and delete the table
# Feel free to rename the models, but don't rename db_table values or field names.
from django.db import models

from role.models import RoleUser

class ActiveUsersManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().exclude(status=0).order_by('-doj')

class Users(models.Model):
    name = models.CharField(max_length=191)
    email = models.CharField(unique=True, max_length=100)
    image = models.CharField(max_length=100)
    password = models.CharField(max_length=191)
    dob = models.DateField(blank=True, null=True)
    doj = models.DateField(blank=True, null=True)
    gender = models.IntegerField(blank=True, null=True)
    blood_group = models.CharField(max_length=3, blank=True, null=True)
    marital_status = models.IntegerField(blank=True, null=True)
    spouse_name = models.CharField(max_length=191, blank=True, null=True)
    phone = models.CharField(max_length=191, blank=True, null=True)
    alt_phone = models.CharField(max_length=191, blank=True, null=True)
    caddress = models.CharField(max_length=191, blank=True, null=True)
    paddress = models.CharField(max_length=191, blank=True, null=True)
    wfr_address = models.CharField(max_length=191, blank=True, null=True)
    remember_token = models.CharField(max_length=100, blank=True, null=True)
    created_at = models.DateTimeField(blank=True, null=True)
    updated_at = models.DateTimeField(blank=True, null=True)
    location = models.IntegerField(blank=True, null=True)
    status = models.PositiveIntegerField()
    goal = models.DecimalField(max_digits=8, decimal_places=2, blank=True, null=True)
    wfh_eligibility = models.IntegerField()
    wfh_eligible_days = models.PositiveIntegerField()
    wfh_expiry_date = models.DateField(blank=True, null=True)
    wfh_start = models.JSONField(blank=True, null=True)
    domain = models.ForeignKey('Domains', models.DO_NOTHING, blank=True, null=True)
    designation = models.ForeignKey('Designations', models.DO_NOTHING, blank=True, null=True)
    last_working_date = models.DateField(blank=True, null=True)
    created_by = models.ForeignKey('self', models.DO_NOTHING, db_column='created_by', blank=True, null=True)
    updated_by = models.ForeignKey('self', models.DO_NOTHING, db_column='updated_by', related_name='users_updated_by_set', blank=True, null=True)
    is_lms_updated = models.IntegerField()

    objects = models.Manager()  # Default manager
    active = ActiveUsersManager()  # Custom manager for active users
    class Meta:
        managed = False
        db_table = 'users'
    
    def __str__(self):
        return f"{self.name}"

    @property
    def is_authenticated(self):
        return True
    
    @property
    def role(self):
        try:
            role_user = RoleUser.objects.get(ep_user_id=self.id)
            return role_user.group.name
        except RoleUser.DoesNotExist:
            return None


class Domains(models.Model):
    name = models.CharField(max_length=191)
    created_at = models.DateTimeField(blank=True, null=True)
    updated_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'domains'


class Designations(models.Model):
    name = models.CharField(max_length=191)
    created_at = models.DateTimeField(blank=True, null=True)
    updated_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'designations'
