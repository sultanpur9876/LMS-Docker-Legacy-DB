from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import RoleUserViewSet

router = DefaultRouter()
router.register(r'', RoleUserViewSet, basename='user-role')

urlpatterns = [
    path('', include(router.urls)),
]
