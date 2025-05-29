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

        section = Section.objects.create(**validated_data)
        CourseSection.objects.create(course=course, section=section)

        for topic_data in topics_data:
            topic_id = topic_data.pop('id', None)
            point_person_user_ids = topic_data.pop('point_person_user_ids', [])
            upload_resource_url = topic_data.pop('upload_resource_url', None)

            # Handle existing or new topic
            if topic_id:
                topic = Topic.objects.filter(id=topic_id).first()
                if not topic:
                    raise serializers.ValidationError(f"Topic with ID {topic_id} not found.")
            else:
                topic = Topic(**topic_data)

            # Save file from URL if provided
            if upload_resource_url:
                filename = urlparse(upload_resource_url).path.split("/")[-1]
                response = requests.get(upload_resource_url)
                if response.status_code == 200:
                    topic.upload_resource.save(filename, ContentFile(response.content), save=False)

            topic.save()

            # Link topic to section
            SectionTopic.objects.get_or_create(section=section, topic=topic)

            # Assign point persons
            for user_id in point_person_user_ids:
                user = Users.objects.filter(id=user_id).first()
                if user:
                    TopicPointPerson.objects.get_or_create(topic=topic, user=user)

        return section
