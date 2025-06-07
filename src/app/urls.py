from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from utils.helpers import health_check

schema_view = settings.SCHEMA_VIEW

v1_patterns = [
    path('auth/', include(('auth.urls', 'auth'), namespace='auth')),
    path('user/', include(('user.urls', 'user'), namespace='user')),
    path('role/', include(('role.urls', 'role'), namespace='role')),
    path('mentorship/', include(('mentorship.urls', 'mentorship'), namespace='mentorship')),
    path('domain-designation/', include(('user.domain_designation_urls', 'domain-designation'), namespace='domain-designation')),
    path('courses/', include(('course.urls', 'course'), namespace='course')),
    path('tags/', include(('course.tags_urls', 'tags'), namespace='tags')),
    path('mytodo/', include(('mytodo.urls', 'mytodo'), namespace='mytodo')),
    path('course-engagement/', include(('course_engagement.urls', 'course-engagement'), namespace='course-engagement')),

]

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/v1/', include((v1_patterns, 'v1'))),
    path('', health_check, name='health-check'),
    # Swagger & Redoc endpoints
    path('elearn/api/docs/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('elearn/redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
]
