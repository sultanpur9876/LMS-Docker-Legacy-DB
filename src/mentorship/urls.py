from rest_framework.routers import DefaultRouter
from django.urls import path, include
from .views import MentorMenteeViewSet

router = DefaultRouter()
router.register(r'mentor-mentees', MentorMenteeViewSet,basename='mentor-mentees')

urlpatterns = [
    path('', include(router.urls)),
]
