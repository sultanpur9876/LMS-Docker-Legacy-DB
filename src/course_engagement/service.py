from django.utils import timezone
from course.models import Topic, SectionTopic, CourseSection
from .models import UserTopicProgress, UserCourseProgress, UserSectionProgress 
from decimal import Decimal, ROUND_HALF_UP
from course.models import Section
from course.serializers import TopicSerializer

def mark_topic_completion(request_user, topic_id, target_user_id, course_id, section_id):
    """
    Handles marking a topic as complete from either a user or a point person/admin.
    
    Returns: dict with message and status
    """
    if request_user.role in ['Admin', 'Super Admin', 'Mentor'] or getattr(request_user, 'role', None) == 'point_person':
        user_id = request_user.id
        marking_as = "point_person"
    else:
        user_id = request_user.id
        marking_as = "user"

    if not topic_id or not user_id:
        return {"error": "Missing topic_id or user_id", "status": 400}
    progress, _ = UserTopicProgress.objects.get_or_create(
        user_id=target_user_id.id,
        topic=topic_id,
        section=section_id,
        course=course_id,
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
    # Update section progress after marking the topic
    section_progress_update = update_section_progress(user_id=target_user_id, course_id=course_id,
                                                      section=section_id,
                                                      topic_id=topic_id,
                                                      )
    course_progress_update = update_course_progtess(user_id=target_user_id, course_id=course_id,
                                                   section=section_id,
                                                   topic_id=topic_id)
    return {
        "message": f"Topic marked as completed by {marking_as}.",
        "is_fully_completed": progress.is_completed,
        "section_progress": section_progress_update,
        "course_progress": course_progress_update,
        "status": 200
    }

def mark_course_as_started(validated_data):
    user = validated_data['user_id']
    course = validated_data['course_id']

    # Get or create progress record
    progress, created = UserCourseProgress.objects.get_or_create(
        user_id=user.id,
        course_id=course.id,
        defaults={'started_at': timezone.now()}
    )

    # Update start time and current section/topic if not set
    if created or progress.started_at is None:
        progress.started_at = timezone.now()

        # Get first section using CourseSection relation
        first_course_section = CourseSection.objects.filter(course=course).order_by('id').first()

        if first_course_section:
            first_section = first_course_section.section

            # Get first topic of that section using SectionTopic (ordered by id as fallback)
            first_section_topic = SectionTopic.objects.filter(section=first_section).order_by('id').first()
            progress.current_section = first_section
            progress.current_topic = first_section_topic.topic if first_section_topic else None

        progress.save()

    return {
        "message": "Course marked as started.",
        "current_section_id": progress.current_section.id if progress.current_section else None,
        "current_topic_id": progress.current_topic.id if progress.current_topic else None,
    }

def update_section_progress(user_id, course_id, section, topic_id):
    """
    Updates the progress for a section based on the user's progress in its topics.

    Returns: dict with message and status
    """
    try:
        topics = SectionTopic.objects.filter(section=section).values_list('topic', flat=True)
    except Section.DoesNotExist:
        return {"error": "Invalid section ID", "status": 400}

    completed_topics = UserTopicProgress.objects.filter(
        user_id=user_id,
        course_id=course_id,
        section_id=section,
        topic_id__in=topics,
        is_completed=True
    ).count()


    total_topics = len(topics)
    progress_percentage = (Decimal(completed_topics) / Decimal(total_topics)) * 100
    progress_percentage = progress_percentage.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    if total_topics == 0:
        return {"error": "No topics found in the section", "status": 400}

    saction_progress, _ = UserSectionProgress.objects.get_or_create(
        user_id=user_id.id,
        course_id=course_id.id,
        section=section
    )
    saction_progress.completed_topics = completed_topics
    saction_progress.is_completed = completed_topics == total_topics
    saction_progress.completed_at = timezone.now() if saction_progress.is_completed else None
    saction_progress.progress_percentage = progress_percentage
    saction_progress.save()

    return {
        "message": "Section progress updated successfully.",
        "is_completed": saction_progress.is_completed,
        "status": 200
    }

def update_course_progtess(user_id, course_id, section, topic_id):
    """
    Updates the progress for a course based on the user's progress in its sections and topics.

    Returns: dict with message and status
    """
    topics = SectionTopic.objects.filter(section=section).values_list('topic', flat=True)

    completed_topics = UserTopicProgress.objects.filter(
        user_id=user_id,
        course_id=course_id,
        topic_id__in=topics,
        is_completed=True
    ).count()

    total_topics = len(topics)
    topic_progress_percentage = (Decimal(completed_topics) / Decimal(total_topics)) * 100 if total_topics > 0 else 0
    topic_progress_percentage = topic_progress_percentage.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    
    course_progress, _ = UserCourseProgress.objects.get_or_create(
        user_id=user_id.id,
        course_id=course_id.id
    )

    course_progress.progress_percentage = topic_progress_percentage
    course_progress.save()

    return {
        "message": "Course progress updated successfully.",
        "is_completed": course_progress.is_completed,
        "status": 200
    }

def get_visible_topics_for_section(section, user, course, all_sections=None):
    try:
        course_progress = UserCourseProgress.objects.get(user=user, course=course)
        current_section = course_progress.current_section
    except UserCourseProgress.DoesNotExist:
        course_progress = None
        current_section = None

    completed_section_ids = set(
        UserSectionProgress.objects
        .filter(user=user, is_completed=True)
        .values_list('section_id', flat=True)
    )

    section_list = list(all_sections) if all_sections else []
    section_index = section_list.index(section) if section in section_list else -1

    if not course_progress and not completed_section_ids:
        if section_index == 0:
            topics = SectionTopic.objects.filter(section=section)
            return [TopicSerializer(st.topic).data for st in topics]
        return []

    is_current_section = (section == current_section)
    is_completed = section.id in completed_section_ids

    if is_completed or is_current_section:
        topics = SectionTopic.objects.filter(section=section)
        return [TopicSerializer(st.topic).data for st in topics]

    return []
