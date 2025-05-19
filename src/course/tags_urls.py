from django.urls import path, include
from rest_framework.routers import DefaultRouter
from course.tags_views import TagViewSet
from .views import CourseViewSet

router = DefaultRouter()
router.register(r'', TagViewSet, basename='tags')
urlpatterns = [
    path('', include(router.urls)),
]
