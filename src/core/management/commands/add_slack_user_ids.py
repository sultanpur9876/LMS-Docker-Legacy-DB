from django.core.management.base import BaseCommand
from slack_integration.services import get_user_id_by_email
from user.models import Users
from slack_integration.models import SlackUser 

class Command(BaseCommand):
    help = 'Collects user_id and email from Users table that are not in SlackUser and adds Slack User ID'

    def handle(self, *args, **kwargs):

        slack_user_ids = SlackUser.objects.values_list('ep_user_id', flat=True)

        users_without_slack = Users.active.exclude(id__in=list(slack_user_ids))

        if not users_without_slack:
            self.stdout.write(self.style.SUCCESS('All users have a Slack user ID already.'))
            return

        for user in users_without_slack:
            slack_user_id = get_user_id_by_email(user.email) 
            if not slack_user_id:
                self.stdout.write(self.style.WARNING(f"No Slack user ID found for user {user.id} with email {user.email}."))
                continue

            slack_user = SlackUser.objects.create(
                ep_user_id=user,
                slack_user_id=slack_user_id
            )
            self.stdout.write(self.style.SUCCESS(f"Added Slack user ID for user {user.id}: {slack_user_id}"))
