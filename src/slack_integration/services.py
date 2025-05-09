#reference: github.com/slackapi/python-slack-sdk

from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError
from django.conf import settings

client = WebClient(token=settings.SLACK_BOT_TOKEN)

def get_user_id_by_email(email):
  try:
    response = client.users_lookupByEmail(email=email.strip())
    user_id = response["user"]["id"]
    return user_id
  except SlackApiError as e:
    print(f"Error fetching user ID for {email}: {e.response['error']}")
  return None
