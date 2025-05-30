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
    upload_resource_url = topic_data.pop('upload_resource_url', None)
    
    topic_data.pop('point_person_user_ids', None)

    if topic_id:
        topic = Topic.objects.filter(id=topic_id).first()
        if not topic:
            raise serializers.ValidationError(f"Topic with ID {topic_id} not found.")
        return topic
    else:
        topic = Topic(**topic_data)

        if upload_resource_url:
            attach_resource_file(topic, upload_resource_url)

        topic.save()
        return topic

def attach_resource_file(topic, upload_resource_url):
    filename = urlparse(upload_resource_url).path.split("/")[-1]
    response = requests.get(upload_resource_url)
    if response.status_code == 200:
        topic.upload_resource.save(filename, ContentFile(response.content), save=False)

def assign_point_persons(topic, user_ids):
    for user_id in user_ids:
        user = Users.objects.filter(id=user_id).first()
        if user:
            TopicPointPerson.objects.get_or_create(topic=topic, user=user)