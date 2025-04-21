from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.core.cache import cache
from role.permissions import IsAdminSuperAdminMentor
from user.authentication import CustomJWTAuthentication
from .models import Domains, Designations
from .serializers import DomainSerializer, DesignationSerializer
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page

class DomainDesignationViewSet(viewsets.ViewSet):
    authentication_classes = [CustomJWTAuthentication]
    permission_classes=[IsAuthenticated, IsAdminSuperAdminMentor]
    
    @method_decorator(cache_page(60 * 60)) 
    @action(detail=False, methods=['get'], url_path='all')
    def list_all(self, request):
        domains = Domains.objects.all()
        designations = Designations.objects.all()
        domain_serializer = DomainSerializer(domains, many=True)
        designation_serializer = DesignationSerializer(designations, many=True)

        return Response({
            'domains': domain_serializer.data,
            'designations': designation_serializer.data
        })