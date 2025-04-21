from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import GoogleLoginViewSet, TokenRefreshViewSet

router = DefaultRouter()
router.register(r'google', GoogleLoginViewSet, basename='auth'),
router.register(r'refresh', TokenRefreshViewSet, basename='token-refresh'),
urlpatterns = [
    path('', include(router.urls)),
]
