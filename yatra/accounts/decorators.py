"""
YATRA - Accounts Decorators
Role-based access control decorators
"""
from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.http import HttpResponseForbidden


def admin_required(view_func):
    """
    Decorator that ensures only users with 'admin' role can access a view.
    Returns 403 for AJAX requests, redirects otherwise.
    Usage:
        @login_required
        @admin_required
        def my_admin_view(request):
            ...
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        # Must be logged in
        if not request.user.is_authenticated:
            return redirect('accounts:login')

        # Must have admin role
        if request.user.role != 'admin':
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return HttpResponseForbidden('Admin access required.')
            messages.error(request, 'You do not have permission to access that page.')
            return redirect('accounts:dashboard')

        return view_func(request, *args, **kwargs)
    return wrapper


def user_required(view_func):
    """
    Decorator that ensures only users with 'user' (traveler) role can access.
    Admins are redirected to their dashboard.
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('accounts:login')

        if request.user.role != 'user':
            messages.info(request, 'Admins do not have access to that page.')
            return redirect('adminpanel:dashboard')

        return view_func(request, *args, **kwargs)
    return wrapper