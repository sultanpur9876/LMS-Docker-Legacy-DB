from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .domanin_designation_views import DomainDesignationViewSet

router = DefaultRouter()
router.register(r'data', DomainDesignationViewSet, basename='data')

urlpatterns = [
    path('', include(router.urls)),
]
