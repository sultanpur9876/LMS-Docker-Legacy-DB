from django.utils import timezone
from course.models import Topic, SectionTopic, CourseSection
from .models import UserTopicProgress, UserCourseProgress 

def mark_topic_completion(request_user, topic_id, target_user_id=None):
    """
    Handles marking a topic as complete from either a user or a point person/admin.
    
    Returns: dict with message and status
    """
    # Determine who is marking and for whom
    if request_user.role in ['Admin', 'Super Admin', 'Mentor'] or getattr(request_user, 'role', None) == 'point_person':
        user_id = request_user.id
        marking_as = "point_person"
    else:
        user_id = request_user.id
        marking_as = "user"

    if not topic_id or not user_id:
        return {"error": "Missing topic_id or user_id", "status": 400}

    try:
        topic = Topic.objects.get(id=topic_id)
        section_topic = SectionTopic.objects.select_related('section').get(topic=topic)
        course_section = CourseSection.objects.select_related('course').get(section=section_topic.section)
    except (Topic.DoesNotExist, SectionTopic.DoesNotExist, CourseSection.DoesNotExist):
        return {"error": "Invalid topic, section, or course relationship", "status": 400}

    progress, _ = UserTopicProgress.objects.get_or_create(
        user_id=target_user_id,
        topic=topic,
        defaults={
            "section": section_topic.section,
            "course": course_section.course
        }
    )

    if marking_as == "user":
        progress.marked_by_user = True
        progress.marked_by_user_at = timezone.now()
    else:
        progress.marked_by_point_person = True
        progress.marked_by_point_person_at = timezone.now()
        progress.marked_by = request_user

    if progress.marked_by_user and progress.marked_by_point_person:
        progress.is_completed = True
        progress.completed_at = timezone.now()
    else:
        progress.is_completed = False
        progress.completed_at = None

    progress.save()

    return {
        "message": f"Topic marked as completed by {marking_as}.",
        "is_fully_completed": progress.is_completed,
        "status": 200
    }

def mark_course_as_started(validated_data):
    user_id = validated_data['user_id']
    course_id = validated_data['course_id']

    progress, created = UserCourseProgress.objects.get_or_create(
        user_id=user_id.id,
        course_id=course_id.id,
        defaults={'started_at': timezone.now()}
    )

    if not created and progress.started_at is None:
        progress.started_at = timezone.now()
        progress.save()

    return {
        "message": "Course marked as started.",
    }
