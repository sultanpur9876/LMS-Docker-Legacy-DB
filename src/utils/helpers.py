from user.models import Users
from django.http import JsonResponse

def get_user_or_none(user_id):
    try:
        return Users.objects.get(id=user_id)
    except Users.DoesNotExist:
        return None

def health_check(request):
    return JsonResponse({'status': 'ok'}, status=200)

from collections import defaultdict
import re

def parse_formdata_to_json(querydict):
    result = defaultdict(dict)

    for key, value in querydict.lists():
        match = re.match(r'^(\d+)\.(.+)$', key)
        if match:
            index = int(match.group(1))
            nested_key = match.group(2)

            # Handle topics[0].title
            if nested_key.startswith('topics['):
                topic_match = re.match(r'topics\[(\d+)\]\.(.+)', nested_key)
                if topic_match:
                    topic_index = int(topic_match.group(1))
                    topic_field = topic_match.group(2)
                    result[index].setdefault('topics', [])
                    while len(result[index]['topics']) <= topic_index:
                        result[index]['topics'].append({})
                    result[index]['topics'][topic_index][topic_field] = value[0]
            else:
                result[index][nested_key] = value[0]

    return list(result.values())
