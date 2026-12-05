"""
YATRA - Navigation Views
Navigation page with OSRM routing, road status warnings
"""
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.conf import settings

import requests
import json


def navigation_view(request):
    """
    Navigation Page
    User enters origin/destination, sees route, warnings
    """
    return render(request, 'navigation/navigation.html', {
        'title': 'Navigation - YATRA',
        'OSRM_BASE_URL': settings.YATRA.get('OSRM_BASE_URL', 'https://router.project-osrm.org'),
    })


@require_http_methods(["GET"])
def geocode_view(request):
    """
    Geocode a place name to coordinates using Nominatim (OpenStreetMap)
    """
    query = request.GET.get('q', '').strip()
    if not query:
        return JsonResponse({'error': 'Query parameter required'}, status=400)

    try:
        # Use Nominatim for geocoding (free, no API key)
        url = 'https://nominatim.openstreetmap.org/search'
        params = {
            'q': query,
            'format': 'json',
            'limit': 5,
            'countrycodes': 'np',  # Nepal only
            'addressdetails': 1,
        }
        headers = {'User-Agent': 'YATRA/1.0 (Nepal Road Navigation)'}
        response = requests.get(url, params=params, headers=headers, timeout=10)
        response.raise_for_status()
        data = response.json()

        results = []
        for item in data:
            results.append({
                'display_name': item.get('display_name', ''),
                'lat': float(item.get('lat', 0)),
                'lon': float(item.get('lon', 0)),
                'type': item.get('type', ''),
                'importance': item.get('importance', 0),
            })

        return JsonResponse({'results': results})

    except requests.RequestException as e:
        return JsonResponse({'error': f'Geocoding failed: {str(e)}'}, status=500)


@require_http_methods(["GET"])
def reverse_geocode_view(request):
    """
    Reverse geocode coordinates to address
    """
    lat = request.GET.get('lat')
    lon = request.GET.get('lon')

    if not lat or not lon:
        return JsonResponse({'error': 'lat and lon parameters required'}, status=400)

    try:
        url = 'https://nominatim.openstreetmap.org/reverse'
        params = {
            'lat': lat,
            'lon': lon,
            'format': 'json',
            'addressdetails': 1,
        }
        headers = {'User-Agent': 'YATRA/1.0 (Nepal Road Navigation)'}
        response = requests.get(url, params=params, headers=headers, timeout=10)
        response.raise_for_status()
        data = response.json()

        return JsonResponse({
            'display_name': data.get('display_name', ''),
            'address': data.get('address', {}),
        })

    except requests.RequestException as e:
        return JsonResponse({'error': f'Reverse geocoding failed: {str(e)}'}, status=500)


@require_http_methods(["GET"])
def route_view(request):
    """
    Get route from OSRM
    Returns route geometry, distance, duration, and road status warnings
    """
    try:
        # Get coordinates
        origin_lat = float(request.GET.get('origin_lat'))
        origin_lon = float(request.GET.get('origin_lon'))
        dest_lat = float(request.GET.get('dest_lat'))
        dest_lon = float(request.GET.get('dest_lon'))
    except (TypeError, ValueError):
        return JsonResponse({'error': 'Invalid coordinates'}, status=400)

    # Build OSRM request
    osrm_base = settings.YATRA.get('OSRM_BASE_URL', 'https://router.project-osrm.org')
    coords = f"{origin_lon},{origin_lat};{dest_lon},{dest_lat}"

    url = f"{osrm_base}/route/v1/driving/{coords}"
    params = {
        'overview': 'full',
        'geometries': 'geojson',
        'steps': 'true',
        'annotations': 'distance,duration',
    }

    try:
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()
        data = response.json()

        if data.get('code') != 'Ok':
            return JsonResponse({'error': 'No route found'}, status=404)

        route = data['routes'][0]

        # Get road status warnings along the route
        warnings = check_route_warnings(route['geometry']['coordinates'])

        return JsonResponse({
            'geometry': route['geometry'],
            'distance_km': round(route['distance'] / 1000, 2),
            'duration_min': round(route['duration'] / 60, 1),
            'warnings': warnings,
            'steps': route.get('legs', [{}])[0].get('steps', []),
        })

    except requests.RequestException as e:
        return JsonResponse({'error': f'Routing failed: {str(e)}'}, status=500)


def check_route_warnings(coordinates):
    """
    Check for road conditions along the route
    Simplified: check if any known closed/landslide roads are near the route
    """
    from roads.models import Road, RoadCondition

    # Get all roads with closed/landslide conditions
    problematic_roads = RoadCondition.objects.filter(
        status__in=['closed', 'landslide'],
        is_verified=True
    ).select_related('road')

    warnings = []
    for condition in problematic_roads:
        road = condition.road
        road_lat = float(road.latitude)
        road_lon = float(road.longitude)

        # Simple distance check (in production, use proper polyline proximity)
        for coord in coordinates:
            coord_lon, coord_lat = coord
            # Rough distance check (~5km threshold)
            dist = ((coord_lat - road_lat) ** 2 + (coord_lon - road_lon) ** 2) ** 0.5
            if dist < 0.05:  # ~5km at this latitude
                warnings.append({
                    'road_id': road.id,
                    'road_name': road.name,
                    'status': condition.status,
                    'status_display': condition.get_status_display(),
                    'description': condition.description,
                    'distance_km': round(dist * 111, 1),  # rough km conversion
                })
                break

    return warnings


def saved_routes_view(request):
    """
    User's saved routes
    """
    from reports_alerts.models import SavedRoute
    from django.contrib.auth.decorators import login_required

    # This will be wrapped with login_required in URL config
    routes = SavedRoute.objects.filter(user=request.user).order_by('-created_at')

    return render(request, 'navigation/saved_routes.html', {
        'title': 'My Saved Routes',
        'routes': routes,
    })