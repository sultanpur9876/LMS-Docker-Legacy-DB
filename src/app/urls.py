from django.contrib import admin
from django.urls import path, include
from django.conf import settings

schema_view = settings.SCHEMA_VIEW

urlpatterns = [
    path('admin/', admin.site.urls),
    # Swagger & Redoc endpoints
    path('elearn/api/docs/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('elearn/redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
]
