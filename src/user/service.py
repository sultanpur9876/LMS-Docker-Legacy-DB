from user.models import Users
from datetime import datetime, timedelta
from django.core.cache import cache
from rest_framework_simplejwt.tokens import RefreshToken
from role.models import RoleUser
from django.contrib.auth.models import Group

def check_user_by_email(email: str):
    try:
        user = Users.active.get(email=email)
        refresh = RefreshToken.for_user(user)
        return {
            "exists": True,
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        }
    except Users.DoesNotExist:
        return None

def get_all_users():
    cached_users = cache.get('all_users_queryset')
    if cached_users is None:
        cached_users = Users.active.all()
        cache.set('all_users_queryset', cached_users, timeout=60 * 5)
    return cached_users

def filter_users(users_queryset, location=None, domain=None, designation=None, new_joinee=False, new_employee=False, get_user_count=False):
    if location:
        users_queryset = users_queryset.filter(location=location)
    if domain:
        users_queryset = users_queryset.filter(domain_id=domain)
    if designation:
        users_queryset = users_queryset.filter(designation_id=designation)
    if new_employee:
        six_month_ago = datetime.today().date() - timedelta(days=183)
        users_queryset = users_queryset.filter(doj__gte=six_month_ago)
    if new_joinee:
        one_month_ago = datetime.today().date() - timedelta(days=30)
        users_queryset = users_queryset.filter(doj__gte=one_month_ago)
    if get_user_count:
        return users_queryset.count()

    return users_queryset

def get_active_mentors():
    """
    Fetch all active users with the mentor role.
    """
    group_names = ['Mentor', 'Admin', 'Super Admin']

    mentor_group = Group.objects.filter(name__in=group_names)
    if not mentor_group:
        return []

    mentor_role_users = RoleUser.objects.filter(group__in=mentor_group)
    mentor_ids = [role_user.ep_user_id for role_user in mentor_role_users]

    return Users.active.filter(id__in=mentor_ids)