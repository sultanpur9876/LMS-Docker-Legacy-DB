from django.utils import timezone
from course.models import Course, SectionTopic, CourseSection
from .models import UserTopicProgress, UserCourseProgress, UserSectionProgress 
from decimal import Decimal, ROUND_HALF_UP
from rest_framework import status

def mark_topic_completion(request_user, topic_id, target_user_id, course_id, section_id):
    """
    Handles marking a topic as complete from a user.
    """
    progress, _ = UserTopicProgress.objects.get_or_create(
        user_id=target_user_id.id,
        topic=topic_id,
        section=section_id,
        course=course_id,
    )
    progress.update_completion_status()
    # Update section progress after marking the topic
    section_progress_update = update_section_progress_for_user(user_id=target_user_id, course_id=course_id,
                                                      section=section_id)
    return {
        "message": f"Topic marked as completed by.",
        "is_fully_completed": progress.is_completed,
        "section_progress": section_progress_update,
        "status": 200
    }

def mark_course_as_started(validated_data):
    user = validated_data['user_id']
    course = validated_data['course_id']

    progress, created = UserCourseProgress.objects.get_or_create(
        user_id=user.id,
        course_id=course.id,
        defaults={'started_at': timezone.now()}
    )

    # Update start time
    if created or progress.started_at is None:
        progress.started_at = timezone.now()
        progress.save()

    return {
        "message": "Course marked as started.",
    }

def update_section_progress_for_user( user, course_id, section):
    """
    Updates the progress for a section based on the user's progress in its topics.

    Returns: dict with message and status
    """
    topics = SectionTopic.objects.filter(section=section).values_list('topic', flat=True)
    completed_topics = UserTopicProgress.objects.filter(user_id=user, course_id=course_id, section_id=section, topic_id__in=topics,
                                                            is_completed=True).count()

    total_topics = len(topics)
    progress_percentage = (Decimal(completed_topics) / Decimal(total_topics)) * 100
    progress_percentage = progress_percentage.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    saction_progress, _ = UserSectionProgress.objects.get_or_create(user_id=user.id, course_id=course_id.id, section=section)

    saction_progress.has_user_completed = completed_topics == total_topics
    saction_progress.user_completed_at = timezone.now() if saction_progress.is_completed else None
    saction_progress.save()

    return {
        "message": "Section progress updated successfully.",
        "is_completed": saction_progress.has_user_completed,
        "progress_percentage": progress_percentage,
        "status": 200
    }

def mark_section_completion_by_admin(request_user, user, course, section):
    """
    Marks a section as completed by a point person or admin,
    but only if the user has already completed it.
    """
    
    # Role check
    if request_user.role not in ['Admin', 'Super Admin', 'Mentor'] or request_user.user.id not in [section.hdr_point_person, section.ddn_point_person]: 
        return {"error": "Unauthorized action.", "status": status.HTTP_403_FORBIDDEN}

    # Get or create the section progress record
    progress, _ = UserSectionProgress.objects.get_or_create(
        user=user,
        course=course,
        section=section
    )

    # Check if user has already completed
    if not progress.has_user_completed:
        return {"error": "User has not marked this section as completed yet.", "status": status.HTTP_400_BAD_REQUEST}

    # Mark section as completed by point person/admin
    progress.marked_by_point_person = True
    progress.marked_by_point_person_at = timezone.now()
    progress.marked_by = request_user

    # Final completion check
    if progress.has_user_completed and progress.marked_by_point_person:
        progress.is_completed = True
        progress.completed_at = timezone.now()

    progress.save()

    return {
        "message": "Section marked as completed.",
        "is_completed": progress.is_completed,
        "status": status.HTTP_200_OK
    }


def calculate_course_progress(user_id, course_id):
    """
    Calculate the accurate course progress (unique topics across all course sections).
    """
    # 1. Get unique topic IDs used in this course (across all sections)
    topic_ids = set(
        SectionTopic.objects.filter(
            section__courses__id=course_id
        ).values_list('topic_id', flat=True)
    )

    total_topics = len(topic_ids)

    # 2. Get unique completed topic IDs by this user in this course
    completed_topic_ids = set(
        UserTopicProgress.objects.filter(
            user_id=user_id,
            course_id=course_id,
            is_completed=True,
            topic_id__in=topic_ids
        ).values_list('topic_id', flat=True)
    )

    completed_topics = len(completed_topic_ids)

    # 3. Compute progress %
    progress = (Decimal(completed_topics) / Decimal(total_topics) * 100) if total_topics > 0 else Decimal(0)
    return progress.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

def no_of_Sections_completed(user_id, course_id):
    """
    Calculate the number of sections completed by the user in a course.
    """
    sections = CourseSection.objects.filter(course=course_id).values_list('section_id', flat=True)
    total_sections = len(sections)
    completed_sections = UserSectionProgress.objects.filter(
        user_id=user_id,
        course_id=course_id,
        section__in=sections,
        is_completed=True
    ).count()
    
    section_progress = f"{completed_sections}/{total_sections}"
    
    return section_progress

def get_visible_topics_for_section(sections, user, course, all_sections=None):
    sections_data = {}
    last_completed_index = -1

    # First, identify completed sections
    section_progress_map = {
        sp.section_id: sp.is_completed
        for sp in UserSectionProgress.objects.filter(user=user, course=course)
    }

    for i, section in enumerate(sections):
        if section.id in section_progress_map and section_progress_map[section.id]:
            # Completed section
            last_completed_index = i
            topics = SectionTopic.objects.filter(section=section).select_related("topic")
            topic_details = [
                {
                    "id": topic.topic.id,
                    "title": topic.topic.title,
                    "content": topic.topic.content,
                    "attach_link": topic.topic.attach_link,
                    "upload_resource_url": topic.topic.upload_resource_url,
                    # "under_review": True if UserTopicProgress.objects.filter( user=user, course=course, section=section, topic=topic.topic,
                    #                         marked_by_point_person=False, marked_by_user=True).exists() else False,
                    # "is_completed": True if UserTopicProgress.objects.filter(user=user, course=course, section=section, topic=topic.topic,
                    #                                                         is_completed=True).exists() else False,
                    # "marked_by_user": True if UserTopicProgress.objects.filter(user=user, course=course, section=section, topic=topic.topic,
                                                                                # marked_by_user=True).exists() else False,
                }
                for topic in topics
            ]
        elif i == last_completed_index + 1:
            # First section after last completed — show as preview
            topics = SectionTopic.objects.filter(section=section).select_related("topic")
            topic_details = [
                {
                    "id": topic.topic.id,
                    "title": topic.topic.title,
                    "content": topic.topic.content,
                    "attach_link": topic.topic.attach_link,
                    "upload_resource_url": topic.topic.upload_resource_url,
                    # "is_completed": True if UserTopicProgress.objects.filter(user=user, course=course, section=section,
                    #                                                             topic=topic.topic).exists() else False,
                    # "under_review": True if UserTopicProgress.objects.filter( user=user, course=course, section=section, topic=topic.topic,
                    #                         marked_by_point_person=False, marked_by_user=True).exists() else False,
                    # "marked_by_user": True if UserTopicProgress.objects.filter(user=user, course=course, section=section, topic=topic.topic,
                    #                                                             marked_by_user=True).exists() else False,
                }
                for topic in topics
            ]
        else:
            # All others
            topic_details = []

        sections_data[i] = {
            "id": section.id,
            "title": section.title,
            "is_draft": section.is_draft,
            "ddn_point_person": {"image":section.ddn_point_person.image, "name": section.ddn_point_person.name} if section.ddn_point_person else None,
            "hdr_point_person": {"image":section.hdr_point_person.image, "name": section.hdr_point_person.name} if section.hdr_point_person else None,
            "topics": topic_details,
        }

    # Case: no section progress at all
    if last_completed_index == -1:
        for i, section in enumerate(sections):
            if i == 0:
                topics = SectionTopic.objects.filter(section=section).select_related("topic")
                topic_details = [
                    {
                        "id": topic.topic.id,
                        "title": topic.topic.title,
                        "content": topic.topic.content,
                        "attach_link": topic.topic.attach_link,
                        "upload_resource_url": topic.topic.upload_resource_url,
                        # "is_completed": True if UserTopicProgress.objects.filter(user=user, course=course, section=section,
                        #                                                             topic=topic.topic).exists() else False,
                        # "under_review": True if UserTopicProgress.objects.filter( user=user, course=course, section=section, topic=topic.topic,
                        #                     marked_by_point_person=False, marked_by_user=True).exists() else False,
                        # "marked_by_user": True if UserTopicProgress.objects.filter(user=user, course=course, section=section, topic=topic.topic,
                        #                                                         marked_by_user=True).exists() else False,
                    }
                    for topic in topics
                ]
            else:
                topic_details = []

            sections_data[i] = {
                "id": section.id,
                "title": section.title,
                "ddn_point_person": {"image":section.ddn_point_person.image, "name": section.ddn_point_person.name} if section.ddn_point_person else None,
                "hdr_point_person": {"image":section.hdr_point_person.image, "name": section.hdr_point_person.name} if section.hdr_point_person else None,
                "is_draft": section.is_draft,
                "topics": topic_details,
            }
    course = Course.objects.get(id=course)
    return {
        "message": "Section-wise topics retrieved successfully.",
        "course": {
                    "id": course.id,
                    "title": course.title,
                    "description": course.description,
                    "duration": f"{course.duration} {course.duration_unit}",
                    "self_paced": course.self_paced,
                    "external_link": course.external_link,
                    "image": course.image.url if course.image else None,
                    "progress": calculate_course_progress(user.id, course.id),
                    "is_started": UserCourseProgress.objects.filter(user_id=user.id, course_id=course.id, started_at__isnull=False).exists(),
                },
        "sections": sections_data,
        "status": 200,
    }