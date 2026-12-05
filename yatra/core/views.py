"""
YATRA - Core Views
Error handlers and utility views
"""
from django.shortcuts import render
from django.http import HttpResponseForbidden, HttpResponseNotFound, HttpResponseServerError


def permission_denied(request, exception=None):
    """403 Forbidden - Custom permission denied page"""
    return HttpResponseForbidden(
        render(request, 'base/403.html', status=403)
    )


def page_not_found(request, exception=None):
    """404 Not Found - Custom page not found page"""
    return HttpResponseNotFound(
        render(request, 'base/404.html', status=404)
    )


def server_error(request):
    """500 Server Error - Custom server error page"""
    return HttpResponseServerError(
        render(request, 'base/500.html', status=500)
    )