# views.py
from rest_framework.decorators import action
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from role.permissions import IsAdminSuperAdminMentor
from .models import Tag
from .serializers import TagSerializer
from user.authentication import CustomJWTAuthentication
from django.db.models import Count
from rest_framework.response import Response

class TagViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoint that allows tags to be viewed.
   """
    queryset = Tag.objects.all()
    serializer_class = TagSerializer
    authentication_classes = [CustomJWTAuthentication]
    permission_classes = [IsAuthenticated,IsAdminSuperAdminMentor]

    @action(detail=False, methods=['get'], url_path='popular')
    def popular_tags(self, request):
        """
        Returns tags ordered by how frequently they are used in courses.
        """
        popular_tags = Tag.objects.annotate(
            usage_count=Count('courses')
        ).filter(usage_count__gt=0).order_by('-usage_count')[:3]

        serializer = self.get_serializer(popular_tags, many=True)
        return Response(serializer.data)