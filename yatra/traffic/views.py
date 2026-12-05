"""
YATRA - Traffic Views
Admin: Traffic management
Public: Traffic display (handled in road detail)
"""
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q

from .models import TrafficInfo
from .forms import TrafficInfoForm
from accounts.decorators import admin_required
from roads.models import Road


@login_required
@admin_required
def admin_traffic_list_view(request):
    """
    Admin: List all traffic info with quick edit
    """
    traffic_qs = TrafficInfo.objects.select_related('road', 'updated_by').order_by('-updated_at')

    # Search
    search = request.GET.get('search', '').strip()
    if search:
        traffic_qs = traffic_qs.filter(
            Q(road__name__icontains=search) |
            Q(road__highway_code__icontains=search) |
            Q(road__district__icontains=search)
        )

    # Filter by level
    level = request.GET.get('level')
    if level in dict(TrafficInfo.LEVEL_CHOICES):
        traffic_qs = traffic_qs.filter(level=level)

    paginator = Paginator(traffic_qs, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'adminpanel/traffic/list.html', {
        'title': 'Traffic Information',
        'page_obj': page_obj,
        'search_query': search,
        'level_filter': level,
    })


@login_required
@admin_required
def admin_traffic_edit_view(request, pk):
    """
    Admin: Edit traffic info for a road
    """
    traffic = get_object_or_404(TrafficInfo, pk=pk)

    if request.method == 'POST':
        form = TrafficInfoForm(request.POST, instance=traffic)
        if form.is_valid():
            traffic = form.save(commit=False)
            traffic.updated_by = request.user
            traffic.save()
            messages.success(request, f'Traffic level updated for {traffic.road.name}.')
            return redirect('adminpanel:traffic_list')
    else:
        form = TrafficInfoForm(instance=traffic)

    return render(request, 'adminpanel/traffic/form.html', {
        'title': f'Update Traffic: {traffic.road.name}',
        'form': form,
        'traffic': traffic,
        'action': 'Update',
    })


@login_required
@admin_required
def admin_traffic_create_view(request):
    """
    Admin: Create traffic info for a road that doesn't have it yet
    """
    # Get roads without traffic info
    roads_without_traffic = Road.objects.exclude(
        traffic_records__isnull=False
    ).order_by('name')

    if request.method == 'POST':
        form = TrafficInfoForm(request.POST)
        if form.is_valid():
            traffic = form.save(commit=False)
            traffic.updated_by = request.user
            traffic.save()
            messages.success(request, f'Traffic info created for {traffic.road.name}.')
            return redirect('adminpanel:traffic_list')
    else:
        form = TrafficInfoForm()
        # If road parameter provided, pre-select it
        road_id = request.GET.get('road')
        if road_id:
            try:
                road = Road.objects.get(pk=road_id)
                form.fields['road'].initial = road
            except Road.DoesNotExist:
                pass

    return render(request, 'adminpanel/traffic/form.html', {
        'title': 'Add Traffic Information',
        'form': form,
        'roads_without_traffic': roads_without_traffic,
        'action': 'Create',
    })