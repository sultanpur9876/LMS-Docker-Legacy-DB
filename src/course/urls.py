from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CourseViewSet
from .saction_topic_management_views import SectionTopicManagementViewSet

router = DefaultRouter()
router.register(r'', CourseViewSet)
router.register(r'sections-topics', SectionTopicManagementViewSet, basename='sections-topics')

urlpatterns = [
    path('', include(router.urls)),
]
