"""
YATRA - Traffic URLs
"""
from django.urls import path
from . import views

app_name = 'traffic'

urlpatterns = [
    # Admin views
    path('admin/', views.admin_traffic_list_view, name='admin_list'),
    path('admin/create/', views.admin_traffic_create_view, name='admin_create'),
    path('admin/<int:pk>/edit/', views.admin_traffic_edit_view, name='admin_edit'),
]