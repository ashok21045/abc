"""
YATRA - Roads Views
Public: Road list, Road detail with map
Admin: CRUD for roads, conditions, landslide zones
"""
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Count, Prefetch
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods

from .models import Road, RoadCondition, LandslideZone
from .forms import RoadForm, RoadConditionForm, RoadConditionUpdateForm, LandslideZoneForm, RoadFilterForm
from accounts.decorators import admin_required, user_required
from accounts.models import User


# ============================================
# PUBLIC VIEWS
# ============================================

def road_list_view(request):
    """
    Public Road List with filtering and search
    """
    form = RoadFilterForm(request.GET)
    roads = Road.objects.filter(is_active=True).select_related().prefetch_related(
        Prefetch('conditions', queryset=RoadCondition.objects.filter(is_verified=True).order_by('-reported_at')),
        'traffic_records'
    )

    if form.is_valid():
        search = form.cleaned_data.get('search', '').strip()
        status = form.cleaned_data.get('status')
        district = form.cleaned_data.get('district')

        if search:
            roads = roads.filter(
                Q(name__icontains=search) |
                Q(highway_code__icontains=search) |
                Q(start_point__icontains=search) |
                Q(end_point__icontains=search)
            )

        if status:
            # Filter roads that have this status as their latest verified condition
            road_ids = RoadCondition.objects.filter(
                status=status, is_verified=True
            ).values_list('road_id', flat=True)
            roads = roads.filter(id__in=road_ids)

        if district:
            roads = roads.filter(district=district)

    # Annotate with current condition for display
    roads = roads.annotate(
        conditions_count=Count('conditions')
    ).order_by('name')

    # Pagination
    paginator = Paginator(roads, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'title': 'Road Conditions - YATRA',
        'page_obj': page_obj,
        'form': form,
        'roads': page_obj.object_list,
    }
    return render(request, 'roads/road_list.html', context)


def road_detail_view(request, pk):
    """
    Public Road Detail View
    Shows current condition, traffic, landslide zones, history, and map
    """
    road = get_object_or_404(Road, pk=pk, is_active=True)

    # Current condition (latest verified)
    current_condition = road.current_condition

    # All verified conditions history
    conditions_history = road.conditions.filter(is_verified=True).order_by('-reported_at')

    # Current traffic
    current_traffic = road.current_traffic

    # Active landslide zones
    landslide_zones = road.landslide_zones_active

    # Active alerts (from reports_alerts app)
    from reports_alerts.models import Alert
    alerts = Alert.objects.filter(road=road, is_active=True).order_by('-created_at')

    context = {
        'title': f'{road.name} - YATRA',
        'road': road,
        'current_condition': current_condition,
        'conditions_history': conditions_history,
        'current_traffic': current_traffic,
        'landslide_zones': landslide_zones,
        'alerts': alerts,
        'map_center_lat': float(road.latitude),
        'map_center_lng': float(road.longitude),
    }
    return render(request, 'roads/road_detail.html', context)


def road_map_data_view(request):
    """
    API endpoint to get road data for map display
    Returns GeoJSON-like data for all roads with current conditions
    """
    roads = Road.objects.filter(is_active=True).select_related().prefetch_related(
        Prefetch('conditions', queryset=RoadCondition.objects.filter(is_verified=True).order_by('-reported_at'))
    )

    features = []
    for road in roads:
        condition = road.current_condition
        status = condition.status if condition else 'unknown'

        features.append({
            'type': 'Feature',
            'geometry': {
                'type': 'Point',
                'coordinates': [float(road.longitude), float(road.latitude)]
            },
            'properties': {
                'id': road.id,
                'name': road.name,
                'highway_code': road.highway_code,
                'start_point': road.start_point,
                'end_point': road.end_point,
                'district': road.district,
                'length_km': float(road.length_km) if road.length_km else 0,
                'status': status,
                'status_display': condition.get_status_display() if condition else 'Unknown',
                'description': condition.description if condition else 'No recent update',
                'last_updated': condition.reported_at.isoformat() if condition else None,
                'traffic_level': road.current_traffic.level if road.current_traffic else 'unknown',
            }
        })

    return JsonResponse({
        'type': 'FeatureCollection',
        'features': features
    })


# ============================================
# ADMIN VIEWS - Roads CRUD
# ============================================

@login_required
@admin_required
def admin_roads_list_view(request):
    """
    Admin: List all roads with quick actions
    """
    roads = Road.objects.all().order_by('name')

    # Search
    search = request.GET.get('search', '').strip()
    if search:
        roads = roads.filter(
            Q(name__icontains=search) |
            Q(highway_code__icontains=search) |
            Q(district__icontains=search)
        )

    paginator = Paginator(roads, 15)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'adminpanel/roads/list.html', {
        'title': 'Manage Roads',
        'page_obj': page_obj,
        'search_query': search,
    })


@login_required
@admin_required
def admin_road_create_view(request):
    """
    Admin: Create new road
    """
    if request.method == 'POST':
        form = RoadForm(request.POST)
        if form.is_valid():
            road = form.save()
            messages.success(request, f'Road "{road.name}" created successfully.')
            return redirect('adminpanel:roads_list')
    else:
        form = RoadForm()

    return render(request, 'adminpanel/roads/form.html', {
        'title': 'Add New Road',
        'form': form,
        'action': 'Create',
    })


@login_required
@admin_required
def admin_road_edit_view(request, pk):
    """
    Admin: Edit existing road
    """
    road = get_object_or_404(Road, pk=pk)

    if request.method == 'POST':
        form = RoadForm(request.POST, instance=road)
        if form.is_valid():
            form.save()
            messages.success(request, f'Road "{road.name}" updated successfully.')
            return redirect('adminpanel:roads_list')
    else:
        form = RoadForm(instance=road)

    return render(request, 'adminpanel/roads/form.html', {
        'title': f'Edit Road: {road.name}',
        'form': form,
        'road': road,
        'action': 'Update',
    })


@login_required
@admin_required
def admin_road_delete_view(request, pk):
    """
    Admin: Delete road (soft delete - set is_active=False)
    """
    road = get_object_or_404(Road, pk=pk)

    if request.method == 'POST':
        road.is_active = False
        road.save()
        messages.success(request, f'Road "{road.name}" has been deactivated.')
        return redirect('adminpanel:roads_list')

    return render(request, 'adminpanel/roads/confirm_delete.html', {
        'title': f'Delete Road: {road.name}',
        'road': road,
    })


# ============================================
# ADMIN VIEWS - Road Conditions
# ============================================

@login_required
@admin_required
def admin_conditions_list_view(request):
    """
    Admin: List all road conditions with verification status
    """
    conditions = RoadCondition.objects.select_related('road', 'verified_by').order_by('-reported_at')

    # Filter
    status = request.GET.get('status')
    if status:
        conditions = conditions.filter(status=status)

    verified = request.GET.get('verified')
    if verified == 'true':
        conditions = conditions.filter(is_verified=True)
    elif verified == 'false':
        conditions = conditions.filter(is_verified=False)

    paginator = Paginator(conditions, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'adminpanel/conditions/list.html', {
        'title': 'Road Conditions',
        'page_obj': page_obj,
        'status_filter': status,
        'verified_filter': verified,
    })


@login_required
@admin_required
def admin_condition_create_view(request):
    """
    Admin: Create new condition update for a road
    """
    if request.method == 'POST':
        form = RoadConditionForm(request.POST)
        if form.is_valid():
            condition = form.save(commit=False)
            condition.verified_by = request.user
            condition.is_verified = True
            condition.save()
            messages.success(request, f'Condition updated for {condition.road.name}.')
            return redirect('adminpanel:conditions_list')
    else:
        # Pre-select road if provided
        road_id = request.GET.get('road')
        form = RoadConditionForm()
        if road_id:
            form.fields['road'].initial = road_id

    return render(request, 'adminpanel/conditions/form.html', {
        'title': 'Add Condition Update',
        'form': form,
        'action': 'Create',
    })


@login_required
@admin_required
def admin_condition_edit_view(request, pk):
    """
    Admin: Edit condition update
    """
    condition = get_object_or_404(RoadCondition, pk=pk)

    if request.method == 'POST':
        form = RoadConditionForm(request.POST, instance=condition)
        if form.is_valid():
            form.save()
            messages.success(request, 'Condition updated successfully.')
            return redirect('adminpanel:conditions_list')
    else:
        form = RoadConditionForm(instance=condition)

    return render(request, 'adminpanel/conditions/form.html', {
        'title': f'Edit Condition: {condition.road.name}',
        'form': form,
        'condition': condition,
        'action': 'Update',
    })


@login_required
@admin_required
@require_http_methods(["POST"])
def admin_condition_verify_view(request, pk):
    """
    Admin: Verify a condition update (AJAX)
    """
    condition = get_object_or_404(RoadCondition, pk=pk)
    condition.is_verified = True
    condition.verified_by = request.user
    condition.save()
    return JsonResponse({'success': True, 'message': 'Condition verified successfully.'})


# ============================================
# ADMIN VIEWS - Landslide Zones
# ============================================

@login_required
@admin_required
def admin_landslides_list_view(request):
    """
    Admin: List all landslide zones
    """
    zones = LandslideZone.objects.select_related('road').order_by('-created_at')

    status = request.GET.get('status')
    if status:
        zones = zones.filter(status=status)

    paginator = Paginator(zones, 15)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'adminpanel/landslides/list.html', {
        'title': 'Landslide Zones',
        'page_obj': page_obj,
        'status_filter': status,
    })


@login_required
@admin_required
def admin_landslide_create_view(request):
    """
    Admin: Create new landslide zone
    """
    if request.method == 'POST':
        form = LandslideZoneForm(request.POST)
        if form.is_valid():
            zone = form.save()
            messages.success(request, f'Landslide zone "{zone.location_name}" created.')
            return redirect('adminpanel:landslides_list')
    else:
        form = LandslideZoneForm()

    return render(request, 'adminpanel/landslides/form.html', {
        'title': 'Add Landslide Zone',
        'form': form,
        'action': 'Create',
    })


@login_required
@admin_required
def admin_landslide_edit_view(request, pk):
    """
    Admin: Edit landslide zone
    """
    zone = get_object_or_404(LandslideZone, pk=pk)

    if request.method == 'POST':
        form = LandslideZoneForm(request.POST, instance=zone)
        if form.is_valid():
            form.save()
            messages.success(request, 'Landslide zone updated successfully.')
            return redirect('adminpanel:landslides_list')
    else:
        form = LandslideZoneForm(instance=zone)

    return render(request, 'adminpanel/landslides/form.html', {
        'title': f'Edit Landslide Zone: {zone.location_name}',
        'form': form,
        'zone': zone,
        'action': 'Update',
    })


@login_required
@admin_required
def admin_landslide_delete_view(request, pk):
    """
    Admin: Delete landslide zone
    """
    zone = get_object_or_404(LandslideZone, pk=pk)

    if request.method == 'POST':
        name = zone.location_name
        zone.delete()
        messages.success(request, f'Landslide zone "{name}" deleted.')
        return redirect('adminpanel:landslides_list')

    return render(request, 'adminpanel/landslides/confirm_delete.html', {
        'title': f'Delete Landslide Zone: {zone.location_name}',
        'zone': zone,
    })


# ============================================
# PUBLIC API - Landslide Zones for Map
# ============================================

def landslide_zones_api_view(request):
    """
    API endpoint to get landslide zones for map display
    Returns GeoJSON-like data for active landslide zones
    """
    zones = LandslideZone.objects.filter(status='active').select_related('road')

    features = []
    for zone in zones:
        features.append({
            'type': 'Feature',
            'geometry': {
                'type': 'Point',
                'coordinates': [float(zone.longitude), float(zone.latitude)]
            },
            'properties': {
                'id': zone.id,
                'location_name': zone.location_name,
                'road__name': zone.road.name,
                'road__highway_code': zone.road.highway_code,
                'severity': zone.severity,
                'status': zone.status,
                'description': zone.description or '',
            }
        })

    return JsonResponse({
        'type': 'FeatureCollection',
        'features': features
    })