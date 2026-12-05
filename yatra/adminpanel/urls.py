"""
YATRA - Admin Panel URLs
"""
from django.urls import path
from . import views

app_name = 'adminpanel'

urlpatterns = [
    # Dashboard
    path('', views.dashboard_view, name='dashboard'),

    # User Management
    path('users/', views.admin_users_list_view, name='users_list'),
    path('users/<int:pk>/', views.admin_user_detail_view, name='user_detail'),
    path('users/<int:pk>/toggle/', views.admin_user_toggle_view, name='user_toggle'),

    # Redirects to other apps' admin views
    path('roads/', views.admin_roads_redirect, name='roads_list'),
    path('conditions/', views.admin_conditions_redirect, name='conditions_list'),
    path('landslides/', views.admin_landslides_redirect, name='landslides_list'),
    path('traffic/', views.admin_traffic_redirect, name='traffic_list'),
    path('reports/', views.admin_reports_redirect, name='reports_list'),
    path('alerts/', views.admin_alerts_redirect, name='alerts_list'),
]