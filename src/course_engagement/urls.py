from rest_framework.routers import DefaultRouter
from django.urls import path, include
from .views import CourseEngagementViewSet

router = DefaultRouter()
router.register(r'', CourseEngagementViewSet,basename='mentor-mentees')

urlpatterns = [
    path('', include(router.urls)),
]
