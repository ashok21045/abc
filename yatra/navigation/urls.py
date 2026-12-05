"""
YATRA - Navigation URLs
"""
from django.urls import path
from django.contrib.auth.decorators import login_required
from . import views

app_name = 'navigation'

urlpatterns = [
    path('', views.navigation_view, name='navigation'),
    path('geocode/', views.geocode_view, name='geocode'),
    path('reverse-geocode/', views.reverse_geocode_view, name='reverse_geocode'),
    path('route/', views.route_view, name='route'),
    path('saved-routes/', login_required(views.saved_routes_view), name='saved_routes'),
]