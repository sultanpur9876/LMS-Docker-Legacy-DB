from user.models import Users

def get_user_or_none(user_id):
    try:
        return Users.objects.get(id=user_id)
    except Users.DoesNotExist:
        return None
