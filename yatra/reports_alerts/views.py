"""
YATRA - Reports & Alerts Views
User: Submit reports, view my reports, saved routes, active alerts
Admin: Review reports, manage alerts
"""
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Count
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.utils import timezone

from .models import Report, Alert, SavedRoute
from .forms import ReportForm, ReportReviewForm, AlertForm, SavedRouteForm
from accounts.decorators import admin_required, user_required
from roads.models import Road, RoadCondition


# ============================================
# PUBLIC VIEWS
# ============================================

def alerts_list_view(request):
    """
    Public: List all active alerts
    """
    alerts = Alert.objects.filter(is_active=True).select_related('road', 'created_by').order_by('-created_at')

    # Filter by severity
    severity = request.GET.get('severity')
    if severity in dict(Alert.SEVERITY_CHOICES):
        alerts = alerts.filter(severity=severity)

    # Filter by road
    road_id = request.GET.get('road')
    if road_id:
        alerts = alerts.filter(road_id=road_id)

    # Pagination
    paginator = Paginator(alerts, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Active roads for filter dropdown
    roads = Road.objects.filter(is_active=True).order_by('name')

    context = {
        'title': 'Active Alerts - YATRA',
        'page_obj': page_obj,
        'severity_filter': severity,
        'road_filter': road_id,
        'roads': roads,
    }
    return render(request, 'reports_alerts/alerts_list.html', context)


def alert_detail_view(request, pk):
    """
    Public: View alert details
    """
    alert = get_object_or_404(Alert, pk=pk, is_active=True)
    return render(request, 'reports_alerts/alert_detail.html', {
        'title': alert.title,
        'alert': alert,
    })


# ============================================
# USER VIEWS (login required)
# ============================================

@login_required
@user_required
def submit_report_view(request):
    """
    User: Submit a new road report
    """
    if request.method == 'POST':
        form = ReportForm(request.POST, request.FILES, user=request.user)
        if form.is_valid():
            report = form.save(commit=False)
            report.user = request.user
            report.save()
            messages.success(request, 'Your report has been submitted for review. Thank you!')
            return redirect('reports_alerts:my_reports')
    else:
        form = ReportForm(user=request.user)

    return render(request, 'reports_alerts/submit_report.html', {
        'title': 'Submit Road Report',
        'form': form,
    })


@login_required
@user_required
def my_reports_view(request):
    """
    User: View all their submitted reports
    """
    reports = Report.objects.filter(user=request.user).select_related('road', 'reviewed_by').order_by('-created_at')

    # Filter by status
    status = request.GET.get('status')
    if status in dict(Report.STATUS_CHOICES):
        reports = reports.filter(status=status)

    paginator = Paginator(reports, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'reports_alerts/my_reports.html', {
        'title': 'My Reports',
        'page_obj': page_obj,
        'status_filter': status,
    })


@login_required
@user_required
def report_detail_view(request, pk):
    """
    User: View details of their report
    """
    report = get_object_or_404(Report, pk=pk, user=request.user)
    return render(request, 'reports_alerts/report_detail.html', {
        'title': f'Report: {report.road.name}',
        'report': report,
    })


@login_required
@user_required
def saved_routes_view(request):
    """
    User: View and manage saved routes
    """
    routes = SavedRoute.objects.filter(user=request.user).order_by('-created_at')

    if request.method == 'POST':
        form = SavedRouteForm(request.POST)
        if form.is_valid():
            route = form.save(commit=False)
            route.user = request.user
            route.save()
            messages.success(request, 'Route saved successfully!')
            return redirect('reports_alerts:saved_routes')
    else:
        form = SavedRouteForm()

    return render(request, 'reports_alerts/saved_routes.html', {
        'title': 'My Saved Routes',
        'routes': routes,
        'form': form,
    })


@login_required
@user_required
@require_http_methods(["POST"])
def save_route_ajax(request):
    """
    AJAX: Save a route from navigation page
    """
    import json
    try:
        data = json.loads(request.body)
        name = data.get('name', '').strip()
        origin = data.get('origin')
        destination = data.get('destination')

        if not name or not origin or not destination:
            return JsonResponse({'success': False, 'error': 'Missing required fields'}, status=400)

        route = SavedRoute.objects.create(
            user=request.user,
            name=name,
            origin=origin,
            destination=destination,
        )
        return JsonResponse({'success': True, 'route_id': route.id})
    except json.JSONDecodeError:
        return JsonResponse({'success': False, 'error': 'Invalid JSON'}, status=400)
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


@login_required
@user_required
@require_http_methods(["POST"])
def delete_saved_route(request, pk):
    """
    User: Delete a saved route
    """
    route = get_object_or_404(SavedRoute, pk=pk, user=request.user)
    route.delete()
    messages.success(request, 'Route deleted.')
    return redirect('reports_alerts:saved_routes')


# ============================================
# ADMIN VIEWS
# ============================================

@login_required
@admin_required
def admin_reports_list_view(request):
    """
    Admin: List all reports with filtering
    """
    reports = Report.objects.select_related('user', 'road', 'reviewed_by').order_by('-created_at')

    # Filters
    status = request.GET.get('status')
    if status in dict(Report.STATUS_CHOICES):
        reports = reports.filter(status=status)

    report_type = request.GET.get('type')
    if report_type in dict(Report.REPORT_TYPES):
        reports = reports.filter(report_type=report_type)

    road_id = request.GET.get('road')
    if road_id:
        reports = reports.filter(road_id=road_id)

    # Search
    search = request.GET.get('search', '').strip()
    if search:
        reports = reports.filter(
            Q(user__full_name__icontains=search) |
            Q(user__email__icontains=search) |
            Q(road__name__icontains=search) |
            Q(description__icontains=search)
        )

    # Annotate with counts for dashboard
    status_counts = Report.objects.values('status').annotate(count=Count('id'))

    paginator = Paginator(reports, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    roads = Road.objects.filter(is_active=True).order_by('name')

    return render(request, 'adminpanel/reports/list.html', {
        'title': 'Review Reports',
        'page_obj': page_obj,
        'status_filter': status,
        'type_filter': report_type,
        'road_filter': road_id,
        'search_query': search,
        'roads': roads,
        'status_counts': {item['status']: item['count'] for item in status_counts},
    })


@login_required
@admin_required
def admin_report_detail_view(request, pk):
    """
    Admin: View and review a report
    """
    report = get_object_or_404(Report, pk=pk)

    if request.method == 'POST':
        form = ReportReviewForm(request.POST, instance=report)
        if form.is_valid():
            report = form.save(commit=False)
            report.reviewed_by = request.user
            report.reviewed_at = timezone.now()

            # If verified and it's a condition report, offer to update road condition
            if report.status == 'verified' and report.report_type == 'condition':
                # This will be handled in the template with a button
                pass

            report.save()
            messages.success(request, f'Report marked as {report.get_status_display()}.')
            return redirect('adminpanel:reports_list')
    else:
        form = ReportReviewForm(instance=report)

    return render(request, 'adminpanel/reports/detail.html', {
        'title': f'Review Report: {report.road.name}',
        'report': report,
        'form': form,
    })


@login_required
@admin_required
@require_http_methods(["POST"])
def admin_report_verify_and_update(request, pk):
    """
    Admin: Verify a report AND update road condition in one action
    """
    report = get_object_or_404(Report, pk=pk)

    if report.report_type != 'condition':
        return JsonResponse({'success': False, 'error': 'Only condition reports can update road status'}, status=400)

    status = request.POST.get('road_status')
    description = request.POST.get('condition_description', '').strip()

    if not status or status not in dict(RoadCondition.STATUS_CHOICES):
        return JsonResponse({'success': False, 'error': 'Invalid road status'}, status=400)

    if not description:
        return JsonResponse({'success': False, 'error': 'Description required'}, status=400)

    # Update report
    report.status = 'verified'
    report.reviewed_by = request.user
    report.reviewed_at = timezone.now()
    report.admin_notes = f"Verified and road condition updated to {status}"
    report.save()

    # Create/update road condition
    condition = RoadCondition.objects.create(
        road=report.road,
        status=status,
        description=description,
        verified_by=request.user,
        is_verified=True,
    )

    return JsonResponse({
        'success': True,
        'message': f'Report verified and road condition updated to {condition.get_status_display()}',
        'condition_id': condition.id,
    })


@login_required
@admin_required
def admin_alerts_list_view(request):
    """
    Admin: Manage alerts
    """
    alerts = Alert.objects.select_related('road', 'created_by').order_by('-created_at')

    # Filters
    severity = request.GET.get('severity')
    if severity in dict(Alert.SEVERITY_CHOICES):
        alerts = alerts.filter(severity=severity)

    is_active = request.GET.get('active')
    if is_active == 'true':
        alerts = alerts.filter(is_active=True)
    elif is_active == 'false':
        alerts = alerts.filter(is_active=False)

    road_id = request.GET.get('road')
    if road_id:
        alerts = alerts.filter(road_id=road_id)

    search = request.GET.get('search', '').strip()
    if search:
        alerts = alerts.filter(
            Q(title__icontains=search) |
            Q(message__icontains=search) |
            Q(road__name__icontains=search)
        )

    paginator = Paginator(alerts, 15)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    roads = Road.objects.filter(is_active=True).order_by('name')

    return render(request, 'adminpanel/alerts/list.html', {
        'title': 'Manage Alerts',
        'page_obj': page_obj,
        'severity_filter': severity,
        'active_filter': is_active,
        'road_filter': road_id,
        'search_query': search,
        'roads': roads,
    })


@login_required
@admin_required
def admin_alert_create_view(request):
    """
    Admin: Create new alert
    """
    if request.method == 'POST':
        form = AlertForm(request.POST)
        if form.is_valid():
            alert = form.save(commit=False)
            alert.created_by = request.user
            alert.save()
            messages.success(request, 'Alert created successfully.')
            return redirect('adminpanel:alerts_list')
    else:
        form = AlertForm()

    return render(request, 'adminpanel/alerts/form.html', {
        'title': 'Create Alert',
        'form': form,
        'action': 'Create',
    })


@login_required
@admin_required
def admin_alert_edit_view(request, pk):
    """
    Admin: Edit alert
    """
    alert = get_object_or_404(Alert, pk=pk)

    if request.method == 'POST':
        form = AlertForm(request.POST, instance=alert)
        if form.is_valid():
            form.save()
            messages.success(request, 'Alert updated successfully.')
            return redirect('adminpanel:alerts_list')
    else:
        form = AlertForm(instance=alert)

    return render(request, 'adminpanel/alerts/form.html', {
        'title': f'Edit Alert: {alert.title}',
        'form': form,
        'alert': alert,
        'action': 'Update',
    })


@login_required
@admin_required
@require_http_methods(["POST"])
def admin_alert_toggle_view(request, pk):
    """
    Admin: Toggle alert active status (AJAX)
    """
    alert = get_object_or_404(Alert, pk=pk)
    alert.is_active = not alert.is_active
    alert.save()

    return JsonResponse({
        'success': True,
        'is_active': alert.is_active,
        'message': f'Alert {"activated" if alert.is_active else "deactivated"}',
    })


@login_required
@admin_required
def admin_alert_delete_view(request, pk):
    """
    Admin: Delete alert
    """
    alert = get_object_or_404(Alert, pk=pk)

    if request.method == 'POST':
        title = alert.title
        alert.delete()
        messages.success(request, f'Alert "{title}" deleted.')
        return redirect('adminpanel:alerts_list')

    return render(request, 'adminpanel/alerts/confirm_delete.html', {
        'title': f'Delete Alert: {alert.title}',
        'alert': alert,
    })