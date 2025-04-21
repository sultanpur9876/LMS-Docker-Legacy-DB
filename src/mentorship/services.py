from django.db.models import Q
from mentorship.models import MentorMentee

def flatten_pairs(data):
    """Convert bulk structure into set of (mentor_id, mentee_id) pairs"""
    return set(
        (item["mentor"], mentee)
        for item in data
        for mentee in item.get("mentees", [])
    )

def bulk_create_mentor_mentees(data):
    if not isinstance(data, list):
        return {"detail": "Expected a list of mentor-mentees."}

    all_pairs = flatten_pairs(data)

    # Fetch existing ones
    existing = set(
        MentorMentee.objects.filter(
            mentor_id__in={m for m, _ in all_pairs},
            mentee_id__in={mt for _, mt in all_pairs}
        ).values_list("mentor_id", "mentee_id")
    )

    to_create = [
        MentorMentee(mentor_id=mentor, mentee_id=mentee)
        for mentor, mentee in all_pairs
        if (mentor, mentee) not in existing
    ]

    MentorMentee.objects.bulk_create(to_create, ignore_conflicts=True)

    return {
        "created": len(to_create),
        "skipped_existing": len(existing)
    }

def bulk_update_mentor_mentees(data):

    if not isinstance(data, list):
        return {"detail": "Expected a list of mentor-mentees."}

    # Delete existing
    all_pairs = flatten_pairs(data)
    delete_q = Q()
    for mentor, mentee in all_pairs:
        delete_q |= Q(mentor_id=mentor, mentee_id=mentee)

    MentorMentee.objects.filter(delete_q).delete()

    # Recreate
    to_create = [MentorMentee(mentor_id=mentor, mentee_id=mentee) for mentor, mentee in all_pairs]
    MentorMentee.objects.bulk_create(to_create)

    return {
        "updated": len(to_create)
    }

def bulk_delete_mentor_mentees(data):
    if not isinstance(data, list):
        return {"detail": "Expected a list of mentor-mentees."}

    all_pairs = flatten_pairs(data)
    delete_q = Q()
    for mentor, mentee in all_pairs:
        delete_q |= Q(mentor_id=mentor, mentee_id=mentee)

    deleted_count, _ = MentorMentee.objects.filter(delete_q).delete()

    return {
        "requested": len(all_pairs),
        "deleted": deleted_count
    }

def get_mentees_for_mentor(user_id):
    return MentorMentee.objects.prefetch_related('mentee').filter(mentor_id=user_id)

def get_mentor_for_mentee(user_id):
    return MentorMentee.objects.prefetch_related('mentor').filter(mentee_id=user_id).first()