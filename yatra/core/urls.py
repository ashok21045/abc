"""
YATRA - Root URL Configuration
Routes URLs to appropriate apps
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import TemplateView

urlpatterns = [
    # Django Admin (for superuser only)
    path('django-admin/', admin.site.urls),

    # Home page
    path('', TemplateView.as_view(template_name='base/home.html'), name='home'),

    # App URLs
    path('accounts/', include('accounts.urls', namespace='accounts')),
    path('roads/', include('roads.urls', namespace='roads')),
    path('traffic/', include('traffic.urls', namespace='traffic')),
    path('navigation/', include('navigation.urls', namespace='navigation')),
    path('reports/', include('reports_alerts.urls', namespace='reports_alerts')),
    path('adminpanel/', include('adminpanel.urls', namespace='adminpanel')),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# Custom error handlers
handler403 = 'core.views.permission_denied'
handler404 = 'core.views.page_not_found'
handler500 = 'core.views.server_error'