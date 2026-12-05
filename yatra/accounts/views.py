"""
YATRA - Accounts Views
Registration, Login, Logout, Profile, Dashboard
"""
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse_lazy
from django.views.generic import TemplateView
from .forms import UserRegistrationForm, UserLoginForm, UserProfileForm, ChangePasswordForm
from .decorators import admin_required, user_required
from reports_alerts.models import Report, Alert, SavedRoute
from roads.models import Road, RoadCondition, LandslideZone
from traffic.models import TrafficInfo


def register_view(request):
    """
    User Registration View
    Creates a new user account with 'user' role
    """
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')

    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Log the user in immediately after registration
            login(request, user)
            messages.success(request, f'Welcome to YATRA, {user.full_name}! Your account has been created.')
            return redirect('accounts:dashboard')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = UserRegistrationForm()

    return render(request, 'accounts/register.html', {'form': form, 'title': 'Register'})


def login_view(request):
    """
    User Login View
    Authenticates user with email and password
    """
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')

    if request.method == 'POST':
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            email = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(request, username=email, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Welcome back, {user.full_name}!')
                # Redirect admin to admin dashboard, user to user dashboard
                if user.is_admin_user:
                    return redirect('adminpanel:dashboard')
                return redirect('accounts:dashboard')
            else:
                messages.error(request, 'Invalid email or password.')
        else:
            messages.error(request, 'Invalid email or password.')
    else:
        form = UserLoginForm()

    return render(request, 'accounts/login.html', {'form': form, 'title': 'Login'})


def logout_view(request):
    """
    User Logout View
    """
    logout(request)
    messages.info(request, 'You have been logged out successfully.')
    return redirect('accounts:login')


@login_required
def dashboard_view(request):
    """
    User Dashboard View
    Shows personalized overview: recent alerts, my reports, saved routes
    """
    user = request.user

    # Admins go to admin dashboard
    if user.is_admin_user:
        return redirect('adminpanel:dashboard')

    context = {
        'title': 'Dashboard',
        'total_reports': Report.objects.filter(user=user).count(),
        'pending_reports': Report.objects.filter(user=user, status='pending').count(),
        'verified_reports': Report.objects.filter(user=user, status='verified').count(),
        'rejected_reports': Report.objects.filter(user=user, status='rejected').count(),
        'saved_routes_count': SavedRoute.objects.filter(user=user).count(),
        'recent_reports': Report.objects.filter(user=user).order_by('-created_at')[:5],
        'saved_routes': SavedRoute.objects.filter(user=user).order_by('-created_at')[:5],
        'active_alerts': Alert.objects.filter(is_active=True).order_by('-created_at')[:5],
        'closed_roads': RoadCondition.objects.filter(
            status__in=['closed', 'landslide'], is_verified=True
        ).select_related('road').order_by('-reported_at')[:5],
    }
    return render(request, 'accounts/dashboard.html', context)


@login_required
def profile_view(request):
    """
    User Profile View
    View and edit profile information
    """
    if request.method == 'POST':
        form = UserProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully.')
            return redirect('accounts:profile')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = UserProfileForm(instance=request.user)

    return render(request, 'accounts/profile.html', {
        'form': form,
        'title': 'My Profile',
        'user_created': request.user.created_at,
    })


@login_required
def change_password_view(request):
    """
    Change Password View
    """
    if request.method == 'POST':
        form = ChangePasswordForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)  # Keep user logged in
            messages.success(request, 'Password changed successfully.')
            return redirect('accounts:profile')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = ChangePasswordForm(request.user)

    return render(request, 'accounts/change_password.html', {
        'form': form,
        'title': 'Change Password'
    })
