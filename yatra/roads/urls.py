"""
YATRA - Roads URLs
"""
from django.urls import path
from . import views

app_name = 'roads'

urlpatterns = [
    # Public views
    path('', views.road_list_view, name='list'),
    path('<int:pk>/', views.road_detail_view, name='detail'),
    path('map/data/', views.road_map_data_view, name='map_data'),

    # Admin views - Roads CRUD
    path('admin/', views.admin_roads_list_view, name='admin_list'),
    path('admin/create/', views.admin_road_create_view, name='admin_create'),
    path('admin/<int:pk>/edit/', views.admin_road_edit_view, name='admin_edit'),
    path('admin/<int:pk>/delete/', views.admin_road_delete_view, name='admin_delete'),

    # Admin views - Conditions
    path('admin/conditions/', views.admin_conditions_list_view, name='admin_conditions_list'),
    path('admin/conditions/create/', views.admin_condition_create_view, name='admin_condition_create'),
    path('admin/conditions/<int:pk>/edit/', views.admin_condition_edit_view, name='admin_condition_edit'),
    path('admin/conditions/<int:pk>/verify/', views.admin_condition_verify_view, name='admin_condition_verify'),

    # Admin views - Landslide Zones
    path('admin/landslides/', views.admin_landslides_list_view, name='admin_landslides_list'),
    path('admin/landslides/create/', views.admin_landslide_create_view, name='admin_landslide_create'),
    path('admin/landslides/<int:pk>/edit/', views.admin_landslide_edit_view, name='admin_landslide_edit'),
    path('admin/landslides/<int:pk>/delete/', views.admin_landslide_delete_view, name='admin_landslide_delete'),

    # Public API
    path('api/landslides/', views.landslide_zones_api_view, name='api_landslides'),
]