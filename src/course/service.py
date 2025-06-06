from user.models import Users
from .models import CourseSection, Section, SectionTopic, Topic, TopicPointPerson
from django.db import transaction
from rest_framework import serializers
from urllib.parse import urlparse
import requests
from django.core.files.base import ContentFile

def create_sections_with_topics(validated_data):
    topics_data = validated_data.pop('topics')
    course = validated_data.pop('course')

    section = create_section_with_course(validated_data, course)

    for topic_data in topics_data:
        topic = get_or_create_topic(topic_data)
        SectionTopic.objects.get_or_create(section=section, topic=topic)
        assign_point_persons(topic, topic_data.get('point_person_user_ids', []))

    return section

def create_section_with_course(section_data, course):
    section = Section.objects.create(**section_data)
    CourseSection.objects.create(course=course, section=section)
    return section

def get_or_create_topic(topic_data):
    topic_id = topic_data.pop('id', None)
    
    topic_data.pop('point_person_user_ids', None)

    if topic_id:
        topic = Topic.objects.filter(id=topic_id).first()
        if not topic:
            raise serializers.ValidationError(f"Topic with ID {topic_id} not found.")
        return topic
    else:
        topic = Topic(**topic_data)

        topic.save()
        return topic


def assign_point_persons(topic, user_ids):
    for user_id in user_ids:
        user = Users.active.filter(id=user_id).first()
        if user:
            TopicPointPerson.objects.get_or_create(topic=topic, user=user)


def update_section_with_topics(updated_data):
    topics_data = updated_data.pop('topics', [])
    course = updated_data.pop('course', None)

    section = validate_section_and_topics(course, updated_data['id'], topics_data)

    # Update section fields
    for attr, value in updated_data.items():
        setattr(section, attr, value)
    section.save()

    if course:
        CourseSection.objects.update_or_create(course=course, section=section)

    new_topic_ids = set()

    for topic_data in topics_data:
        topic = update_topic(topic_data)
        new_topic_ids.add(topic.id)

        # Create relationship if not exists
        SectionTopic.objects.update_or_create(section=section, topic=topic)

        # Reassign point persons
        TopicPointPerson.objects.filter(topic=topic).delete()
        assign_point_persons(topic, topic_data.get('point_person_user_ids', []))

    # Remove old topics not in updated list
    SectionTopic.objects.filter(section=section).exclude(topic_id__in=new_topic_ids).delete()

    return section

def update_topic(topic_data):
    topic_id = topic_data.pop('id', None)
    # upload_resource_url = topic_data.pop('upload_resource_url', None)

    if not topic_id:
        raise serializers.ValidationError("Topic ID is required for updating.")

    topic = Topic.objects.filter(id=topic_id).first()
    if not topic:
        raise serializers.ValidationError(f"Topic with ID {topic_id} not found.")

    # Update topic fields
    for attr, value in topic_data.items():
        setattr(topic, attr, value)

    topic.save()
    return topic

def is_section_linked_with_course(course, section):
    """
    Checks if a section is linked with a course.
    """
    return CourseSection.objects.filter(course=course, section=section).exists()

def is_topic_linked_with_section(section, topic):
    """
    Checks if a topic is linked with a section.
   """
    return SectionTopic.objects.filter(section=section, topic=topic).exists()

def validate_section_and_topics(course, section_id, topics_data):
    """
    Validates if the section is linked with the course and if the topics are linked with the section.
    """
    try:
        section = Section.objects.get(id=section_id)
    except Section.DoesNotExist:
        raise serializers.ValidationError("Section not found.")

    # Check if section is linked with the course
    if course and not is_section_linked_with_course(course, section):
        raise serializers.ValidationError("Section is not linked with the provided course.")

    # Validate topics
    for topic_data in topics_data:
        topic_id = topic_data.get('id')
        if topic_id:
            try:
                topic = Topic.objects.get(id=topic_id)
            except Topic.DoesNotExist:
                raise serializers.ValidationError(f"Topic with not found.")

            if not is_topic_linked_with_section(section, topic):
                raise serializers.ValidationError(f"Topic is not linked with the section.")

    return section
