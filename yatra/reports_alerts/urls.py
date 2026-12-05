"""
YATRA - Reports & Alerts URLs
"""
from django.urls import path
from django.contrib.auth.decorators import login_required
from . import views

app_name = 'reports_alerts'

urlpatterns = [
    # Public views
    path('alerts/', views.alerts_list_view, name='alerts_list'),
    path('alerts/<int:pk>/', views.alert_detail_view, name='alert_detail'),

    # User views (login required)
    path('submit/', login_required(views.submit_report_view), name='submit_report'),
    path('my-reports/', login_required(views.my_reports_view), name='my_reports'),
    path('my-reports/<int:pk>/', login_required(views.report_detail_view), name='report_detail'),
    path('saved-routes/', login_required(views.saved_routes_view), name='saved_routes'),
    path('save-route/', login_required(views.save_route_ajax), name='save_route_ajax'),
    path('saved-routes/<int:pk>/delete/', login_required(views.delete_saved_route), name='delete_saved_route'),

    # Admin views
    path('admin/reports/', views.admin_reports_list_view, name='admin_reports_list'),
    path('admin/reports/<int:pk>/', views.admin_report_detail_view, name='admin_report_detail'),
    path('admin/reports/<int:pk>/verify-update/', views.admin_report_verify_and_update, name='admin_report_verify_update'),

    path('admin/alerts/', views.admin_alerts_list_view, name='admin_alerts_list'),
    path('admin/alerts/create/', views.admin_alert_create_view, name='admin_alert_create'),
    path('admin/alerts/<int:pk>/edit/', views.admin_alert_edit_view, name='admin_alert_edit'),
    path('admin/alerts/<int:pk>/toggle/', views.admin_alert_toggle_view, name='admin_alert_toggle'),
    path('admin/alerts/<int:pk>/delete/', views.admin_alert_delete_view, name='admin_alert_delete'),
]