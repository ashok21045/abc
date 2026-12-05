"""
YATRA - Admin Panel Views
Custom admin dashboard with counts, user management
"""
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Count
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.http import require_http_methods

from accounts.models import User
from accounts.decorators import admin_required
from roads.models import Road, RoadCondition, LandslideZone
from traffic.models import TrafficInfo
from reports_alerts.models import Report, Alert


@login_required
@admin_required
def dashboard_view(request):
    """
    Admin Dashboard with overview counts and quick actions
    """
    # Counts for dashboard cards
    stats = {
        'total_roads': Road.objects.filter(is_active=True).count(),
        'total_users': User.objects.filter(role='user', is_active=True).count(),
        'total_admins': User.objects.filter(role='admin', is_active=True).count(),
        'pending_reports': Report.objects.filter(status='pending').count(),
        'active_alerts': Alert.objects.filter(is_active=True).count(),
        'closed_roads': RoadCondition.objects.filter(
            status__in=['closed', 'landslide'], is_verified=True
        ).values('road').distinct().count(),
        'landslide_zones': LandslideZone.objects.filter(status='active').count(),
        'heavy_traffic': TrafficInfo.objects.filter(level='heavy').count(),
    }

    # Recent activity
    recent_reports = Report.objects.select_related('user', 'road').order_by('-created_at')[:5]
    recent_alerts = Alert.objects.select_related('road', 'created_by').order_by('-created_at')[:5]
    recent_conditions = RoadCondition.objects.select_related('road', 'verified_by').filter(is_verified=True).order_by('-reported_at')[:5]

    # Roads needing attention (closed/landslide)
    problem_roads = RoadCondition.objects.filter(
        status__in=['closed', 'landslide'], is_verified=True
    ).select_related('road').order_by('-reported_at')[:5]

    context = {
        'title': 'Admin Dashboard',
        'stats': stats,
        'recent_reports': recent_reports,
        'recent_alerts': recent_alerts,
        'recent_conditions': recent_conditions,
        'problem_roads': problem_roads,
    }
    return render(request, 'adminpanel/dashboard.html', context)


# ============================================
# USER MANAGEMENT
# ============================================

@login_required
@admin_required
def admin_users_list_view(request):
    """
    Admin: Manage users (activate/deactivate)
    """
    users = User.objects.all().order_by('-created_at')

    # Filters
    role = request.GET.get('role')
    if role in ['user', 'admin']:
        users = users.filter(role=role)

    is_active = request.GET.get('active')
    if is_active == 'true':
        users = users.filter(is_active=True)
    elif is_active == 'false':
        users = users.filter(is_active=False)

    search = request.GET.get('search', '').strip()
    if search:
        users = users.filter(
            Q(full_name__icontains=search) |
            Q(email__icontains=search) |
            Q(phone__icontains=search)
        )

    # Stats for dashboard
    user_stats = User.objects.values('role', 'is_active').annotate(count=Count('id'))

    paginator = Paginator(users, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'adminpanel/users/list.html', {
        'title': 'Manage Users',
        'page_obj': page_obj,
        'role_filter': role,
        'active_filter': is_active,
        'search_query': search,
        'user_stats': user_stats,
    })


@login_required
@admin_required
@require_http_methods(["POST"])
def admin_user_toggle_view(request, pk):
    """
    Admin: Toggle user active status (AJAX)
    """
    user = get_object_or_404(User, pk=pk)

    # Prevent deactivating self
    if user == request.user:
        return JsonResponse({'success': False, 'error': 'Cannot deactivate yourself'}, status=400)

    # Prevent modifying other admins (optional - superusers can)
    if user.role == 'admin' and not request.user.is_superuser:
        return JsonResponse({'success': False, 'error': 'Cannot modify other admins'}, status=400)

    user.is_active = not user.is_active
    user.save()

    return JsonResponse({
        'success': True,
        'is_active': user.is_active,
        'message': f'User {"activated" if user.is_active else "deactivated"}',
    })


@login_required
@admin_required
def admin_user_detail_view(request, pk):
    """
    Admin: View user details and their reports/routes
    """
    user = get_object_or_404(User, pk=pk)

    reports = Report.objects.filter(user=user).select_related('road').order_by('-created_at')[:10]
    saved_routes = user.saved_routes.all()[:10]

    return render(request, 'adminpanel/users/detail.html', {
        'title': f'User: {user.full_name}',
        'target_user': user,
        'reports': reports,
        'saved_routes': saved_routes,
    })


# ============================================
# ADMIN PANEL URL ROUTING (redirects to other apps)
# ============================================

# The following views just redirect to the appropriate app's admin views
# This provides a unified admin panel navigation

@login_required
@admin_required
def admin_roads_redirect(request):
    return redirect('roads:admin_list')


@login_required
@admin_required
def admin_conditions_redirect(request):
    return redirect('roads:admin_conditions_list')


@login_required
@admin_required
def admin_landslides_redirect(request):
    return redirect('roads:admin_landslides_list')


@login_required
@admin_required
def admin_traffic_redirect(request):
    return redirect('traffic:admin_list')


@login_required
@admin_required
def admin_reports_redirect(request):
    return redirect('reports_alerts:admin_reports_list')


@login_required
@admin_required
def admin_alerts_redirect(request):
    return redirect('reports_alerts:admin_alerts_list')