from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group


def init_groups():
    # Check if the group already exists
    if not Group.objects.filter(name="Super Admin").exists():
        Group.objects.create(name="Super Admin")

    if not Group.objects.filter(name="Admin").exists():
        Group.objects.create(name="Admin")

    if not Group.objects.filter(name="Mentor").exists():
        Group.objects.create(name="Mentor")

class Command(BaseCommand):
    help = "Creates default groups if they do not exist"

    def handle(self, *args, **options):
        init_groups()
        self.stdout.write(self.style.SUCCESS("Default groups created successfully"))
