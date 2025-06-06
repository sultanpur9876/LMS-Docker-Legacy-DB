from user.models import Users
from django.http import JsonResponse

def get_user_or_none(user_id):
    try:
        return Users.active.get(id=user_id)
    except Users.DoesNotExist:
        return None

def health_check(request):
    return JsonResponse({'status': 'ok'}, status=200)

BENCHMARK_COLORS = {
    'in_progress': '#EEB61E',
    'completed': '#4CAF50',
    'need_clarity': '#FF4C4C',
}

