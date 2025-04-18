from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import GoogleLoginViewSet

router = DefaultRouter()
router.register(r'google', GoogleLoginViewSet, basename='auth')

urlpatterns = [
    path('', include(router.urls)),
]
