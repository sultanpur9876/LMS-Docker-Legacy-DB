from rest_framework.routers import DefaultRouter
from .views import ToDoAssignmentViewSet, ToDoViewSet
from django.urls import path, include

router = DefaultRouter()
router.register(r'todos', ToDoViewSet,basename='mytodos')
router.register(r'', ToDoAssignmentViewSet, basename='todo-assignments') 

urlpatterns = [
    path('', include(router.urls)),
]
