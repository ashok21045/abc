/**
 * YATRA - Map Module
 * Leaflet.js + OSRM Routing
 * Separated for easy provider swapping
 */

const YATRA_MAP = (function() {
    'use strict';

    // Configuration
    const CONFIG = {
        tileUrl: 'https://tile.openstreetmap.de/{z}/{x}/{y}.png',

        tileAttribution:
        '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
        tileAttribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
        osmrmUrl: 'https://router.project-osrm.org',
        defaultCenter: [27.7172, 85.3240], // Kathmandu
        defaultZoom: 8,
        markerIcons: {
            open: '🟢',
            congested: '🟠',
            under_construction: '🔵',
            closed: '🔴',
            landslide: '🟤',
        },
        statusColors: {
            open: '#28a745',
            congested: '#ffc107',
            under_construction: '#17a2b8',
            closed: '#dc3545',
            landslide: '#6c4a2b',
        },
    };

    // Map instance
    let map = null;
    let routingControl = null;
    let roadMarkers = L.layerGroup();
    let landslideMarkers = L.layerGroup();
    let routeLayer = null;
    let originMarker = null;
    let destMarker = null;
    let userLocationMarker = null;

    // State
    let state = {
        origin: null,
        destination: null,
        showRoadConditions: true,
        showLandslides: true,
    };

    /**
     * Initialize the map
     * @param {string} containerId - DOM element ID for map container
     * @param {Object} options - Optional configuration
     */
    function init(containerId, options = {}) {
        const container = document.getElementById(containerId);
        if (!container) {
            console.error(`Map container #${containerId} not found`);
            return null;
        }

        // Merge config
        Object.assign(CONFIG, options);

        // Create map
        map = L.map(containerId, {
            center: CONFIG.defaultCenter,
            zoom: CONFIG.defaultZoom,
            zoomControl: true,
            attributionControl: true,
        });

        // Add tile layer
        L.tileLayer(CONFIG.tileUrl, {
            attribution: CONFIG.tileAttribution,
            maxZoom: 19,
        }).addTo(map);

        // Add layer groups
        roadMarkers.addTo(map);
        landslideMarkers.addTo(map);

        // Add legend
        addLegend();

        // Add click handler for setting origin/destination
        map.on('click', onMapClick);

        console.log('YATRA Map initialized');
        return map;
    }

    /**
     * Add legend to map
     */
    function addLegend() {
        const legend = L.control({ position: 'bottomright' });

        legend.onAdd = function() {
            const div = L.DomUtil.create('div', 'map-legend card shadow-sm');
            div.innerHTML = `
                <div class="card-header bg-white fw-bold py-2 px-3">
                    Road Status Legend
                    <button type="button" class="btn-close btn-close-white float-end" onclick="this.parentElement.parentElement.style.display='none'"></button>
                </div>
                <div class="card-body py-2 px-3" style="font-size: 0.85rem;">
                    <div class="d-flex align-items-center mb-1">
                        <span class="badge bg-success me-2">Open</span>
                        <small class="text-muted">Clear for travel</small>
                    </div>
                    <div class="d-flex align-items-center mb-1">
                        <span class="badge bg-warning text-dark me-2">Congested</span>
                        <small class="text-muted">Heavy traffic expected</small>
                    </div>
                    <div class="d-flex align-items-center mb-1">
                        <span class="badge bg-info me-2">Under Construction</span>
                        <small class="text-muted">Road works in progress</small>
                    </div>
                    <div class="d-flex align-items-center mb-1">
                        <span class="badge bg-danger me-2">Closed</span>
                        <small class="text-muted">Road not passable</small>
                    </div>
                    <div class="d-flex align-items-center mb-1">
                        <span class="badge bg-dark me-2">Landslide</span>
                        <small class="text-muted">Landslide affected area</small>
                    </div>
                    <hr class="my-2">
                    <div class="d-flex align-items-center mb-1">
                        <i class="bi bi-exclamation-triangle-fill text-danger me-2"></i>
                        <small>Active landslide zone</small>
                    </div>
                    <div class="d-flex align-items-center">
                        <i class="bi bi-geo-alt-fill text-primary me-2"></i>
                        <small>Road marker (click for details)</small>
                    </div>
                </div>
            `;
            return div;
        };

        legend.addTo(map);
        return legend;
    }

    /**
     * Handle map click - set origin or destination
     */
    function onMapClick(e) {
        const { lat, lng } = e.latlng;

        if (!state.origin) {
            setOrigin({ lat, lng });
        } else if (!state.destination) {
            setDestination({ lat, lng });
        } else {
            // Both set - replace origin
            clearRoute();
            setOrigin({ lat, lng });
        }
    }

    /**
     * Set origin point
     */
    function setOrigin(coords) {
        state.origin = coords;

        if (originMarker) {
            map.removeLayer(originMarker);
        }

        originMarker = L.marker([coords.lat, coords.lng], {
            icon: createMarkerIcon('origin', '🟢'),
            draggable: true,
        }).addTo(map);

        originMarker.on('dragend', (e) => {
            state.origin = e.target.getLatLng();
            updateOriginInput();
            if (state.destination) calculateRoute();
        });

        originMarker.bindPopup('<b>Origin</b><br>Drag to adjust').openPopup();
        updateOriginInput();

        if (state.destination) {
            calculateRoute();
        }
    }

    /**
     * Set destination point
     */
    function setDestination(coords) {
        state.destination = coords;

        if (destMarker) {
            map.removeLayer(destMarker);
        }

        destMarker = L.marker([coords.lat, coords.lng], {
            icon: createMarkerIcon('destination', '🔴'),
            draggable: true,
        }).addTo(map);

        destMarker.on('dragend', (e) => {
            state.destination = e.target.getLatLng();
            updateDestinationInput();
            calculateRoute();
        });

        destMarker.bindPopup('<b>Destination</b><br>Drag to adjust').openPopup();
        updateDestinationInput();
        calculateRoute();
    }

    /**
     * Create custom marker icon with emoji
     */
    function createMarkerIcon(type, emoji) {
        return L.divIcon({
            className: `custom-marker custom-marker-${type}`,
            html: `<div class="marker-inner">${emoji}</div>`,
            iconSize: [40, 40],
            iconAnchor: [20, 40],
            popupAnchor: [0, -40],
        });
    }

    /**
     * Update origin input field
     */
    function updateOriginInput() {
        const input = document.getElementById('origin-coords');
        if (input && state.origin) {
            input.value = `${state.origin.lat.toFixed(6)},${state.origin.lng.toFixed(6)}`;
        }
        const nameInput = document.getElementById('origin-name');
        if (nameInput) {
            reverseGeocode(state.origin.lat, state.origin.lng, nameInput);
        }
    }

    /**
     * Update destination input field
     */
    function updateDestinationInput() {
        const input = document.getElementById('destination-coords');
        if (input && state.destination) {
            input.value = `${state.destination.lat.toFixed(6)},${state.destination.lng.toFixed(6)}`;
        }
        const nameInput = document.getElementById('destination-name');
        if (nameInput) {
            reverseGeocode(state.destination.lat, state.destination.lng, nameInput);
        }
    }

    /**
     * Reverse geocode coordinates to address
     */
    function reverseGeocode(lat, lng, targetInput) {
        fetch(`/navigation/reverse-geocode/?lat=${lat}&lon=${lng}`)
            .then(r => r.json())
            .then(data => {
                if (targetInput && data.display_name) {
                    targetInput.value = data.display_name.split(',')[0];
                }
            })
            .catch(console.error);
    }

    /**
     * Geocode address to coordinates
     */
    function geocode(query, callback) {
        fetch(`/navigation/geocode/?q=${encodeURIComponent(query)}`)
            .then(r => r.json())
            .then(data => {
                if (callback && data.results && data.results.length > 0) {
                    const result = data.results[0];
                    callback({ lat: result.lat, lng: result.lon, name: result.display_name });
                }
            })
            .catch(console.error);
    }

    /**
     * Calculate route using OSRM
     */
    function calculateRoute() {
        if (!state.origin || !state.destination) return;

        const url = `${CONFIG.osmrmUrl}/route/v1/driving/${state.origin.lng},${state.origin.lat};${state.destination.lng},${state.destination.lat}`;
        const params = new URLSearchParams({
            overview: 'full',
            geometries: 'geojson',
            steps: 'true',
            annotations: 'distance,duration',
        });

        showRouteLoading(true);

        fetch(`${url}?${params}`)
            .then(r => r.json())
            .then(data => {
                showRouteLoading(false);
                if (data.code === 'Ok') {
                    displayRoute(data.routes[0]);
                    checkRouteWarnings(data.routes[0].geometry.coordinates);
                } else {
                    showRouteError('No route found between these points');
                }
            })
            .catch(err => {
                showRouteLoading(false);
                showRouteError('Routing service unavailable: ' + err.message);
            });
    }

    /**
     * Display route on map
     */
    function displayRoute(route) {
        clearRoute();

        // Create route layer
        routeLayer = L.geoJSON(route.geometry, {
            style: {
                color: '#0d6efd',
                weight: 5,
                opacity: 0.8,
                lineCap: 'round',
                lineJoin: 'round',
            },
        }).addTo(map);

        // Fit map to route
        map.fitBounds(routeLayer.getBounds(), { padding: [50, 50] });

        // Update route info panel
        updateRouteInfo(route.distance / 1000, route.duration / 60);

        // Add route to map
        console.log('Route displayed:', route.distance, 'meters,', route.duration, 'seconds');
    }

    /**
     * Update route info panel
     */
    function updateRouteInfo(distanceKm, durationMin) {
        const distEl = document.getElementById('route-distance');
        const timeEl = document.getElementById('route-duration');

        if (distEl) distEl.textContent = `${distanceKm.toFixed(1)} km`;
        if (timeEl) timeEl.textContent = `${durationMin.toFixed(0)} min`;
    }

    /**
     * Check for road warnings along route
     */
    function checkRouteWarnings(coordinates) {
        // Request warnings from backend
        const origin = state.origin;
        const dest = state.destination;

        fetch(`/navigation/route/?origin_lat=${origin.lat}&origin_lon=${origin.lng}&dest_lat=${dest.lat}&dest_lon=${dest.lng}`)
            .then(r => r.json())
            .then(data => {
                if (data.warnings && data.warnings.length > 0) {
                    showRouteWarnings(data.warnings);
                } else {
                    hideRouteWarnings();
                }
            })
            .catch(console.error);
    }

    /**
     * Show route warnings banner
     */
    function showRouteWarnings(warnings) {
        const container = document.getElementById('route-warnings');
        if (!container) return;

        let html = '<div class="alert alert-warning alert-dismissible fade show" role="alert">';
        html += '<h6 class="alert-heading"><i class="bi bi-exclamation-triangle-fill me-2"></i>Route Warnings</h6>';

        warnings.forEach(w => {
            const badgeClass = {
                'closed': 'bg-danger',
                'landslide': 'bg-dark',
            }[w.status] || 'bg-warning';

            html += `
                <div class="mb-2">
                    <span class="badge ${badgeClass} me-2">${w.status_display}</span>
                    <strong>${w.road_name}</strong>
                    <small class="text-muted d-block">${w.description}</small>
                </div>
            `;
        });

        html += '<button type="button" class="btn-close" data-bs-dismiss="alert"></button>';
        html += '</div>';

        container.innerHTML = html;
    }

    /**
     * Hide route warnings
     */
    function hideRouteWarnings() {
        const container = document.getElementById('route-warnings');
        if (container) container.innerHTML = '';
    }

    /**
     * Show route loading state
     */
    function showRouteLoading(show) {
        const btn = document.getElementById('calculate-route-btn');
        if (btn) {
            btn.disabled = show;
            btn.innerHTML = show
                ? '<span class="spinner-border spinner-border-sm me-2"></span>Calculating...'
                : '<i class="bi bi-signpost-fill me-1"></i>Get Route';
        }
    }

    /**
     * Show route error
     */
    function showRouteError(message) {
        const container = document.getElementById('route-warnings');
        if (container) {
            container.innerHTML = `
                <div class="alert alert-danger alert-dismissible fade show" role="alert">
                    <i class="bi bi-x-circle-fill me-2"></i>${message}
                    <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
                </div>
            `;
        }
    }

    /**
     * Clear route from map
     */
    function clearRoute() {
        if (routeLayer) {
            map.removeLayer(routeLayer);
            routeLayer = null;
        }
        hideRouteWarnings();
        updateRouteInfo(0, 0);
    }

    /**
     * Load road conditions onto map
     */
    function loadRoadConditions(roadsData) {
        roadMarkers.clearLayers();

        roadsData.forEach(road => {
            const color = CONFIG.statusColors[road.properties.status] || '#6c757d';
            const statusDisplay = road.properties.status_display || road.properties.status;

            const marker = L.circleMarker([road.geometry.coordinates[1], road.geometry.coordinates[0]], {
                radius: 8,
                fillColor: color,
                color: '#fff',
                weight: 2,
                opacity: 1,
                fillOpacity: 0.9,
            }).addTo(roadMarkers);

            marker.bindPopup(`
                <div class="road-popup">
                    <h6 class="mb-1">${road.properties.name}</h6>
                    <small class="text-muted">${road.properties.highway_code}</small>
                    <hr class="my-2">
                    <span class="badge" style="background-color: ${color}">${statusDisplay}</span>
                    <div class="mt-2 small">${road.properties.description}</div>
                    ${road.properties.last_updated ? `<div class="mt-1 text-muted small">Updated: ${new Date(road.properties.last_updated).toLocaleString()}</div>` : ''}
                    <a href="/roads/${road.properties.id}/" class="btn btn-sm btn-outline-primary mt-2 w-100">View Details</a>
                </div>
            `, { maxWidth: 300 });
        });
    }

    /**
     * Load landslide zones onto map
     */
    function loadLandslideZones(zonesData) {
        landslideMarkers.clearLayers();

        zonesData.forEach(zone => {
            const color = zone.severity === 'critical' ? '#6c4a2b' : '#dc3545';

            const marker = L.circleMarker([zone.latitude, zone.longitude], {
                radius: 10,
                fillColor: color,
                color: '#fff',
                weight: 2,
                opacity: 1,
                fillOpacity: 0.9,
            }).addTo(landslideMarkers);

            marker.bindPopup(`
                <div class="landslide-popup">
                    <h6 class="mb-1 text-danger"><i class="bi bi-exclamation-triangle-fill me-1"></i>${zone.location_name}</h6>
                    <small class="text-muted">${zone.road__name}</small>
                    <hr class="my-2">
                    <span class="badge bg-${zone.severity === 'critical' ? 'dark' : 'danger'}">${zone.severity.toUpperCase()}</span>
                    <span class="badge bg-secondary ms-1">${zone.status}</span>
                    ${zone.description ? `<div class="mt-2 small">${zone.description}</div>` : ''}
                </div>
            `, { maxWidth: 300 });
        });
    }

    /**
     * Toggle road conditions layer
     */
    function toggleRoadConditions(show) {
        state.showRoadConditions = show;
        if (show) {
            roadMarkers.addTo(map);
        } else {
            map.removeLayer(roadMarkers);
        }
    }

    /**
     * Toggle landslide zones layer
     */
    function toggleLandslides(show) {
        state.showLandslides = show;
        if (show) {
            landslideMarkers.addTo(map);
        } else {
            map.removeLayer(landslideMarkers);
        }
    }

    /**
     * Get user's current location
     */
    function locateUser() {
        if (!navigator.geolocation) {
            alert('Geolocation is not supported by your browser');
            return;
        }

        navigator.geolocation.getCurrentPosition(
            pos => {
                const coords = { lat: pos.coords.latitude, lng: pos.coords.longitude };
                if (userLocationMarker) map.removeLayer(userLocationMarker);
                userLocationMarker = L.marker([coords.lat, coords.lng], {
                    icon: createMarkerIcon('user', '📍'),
                }).addTo(map);
                userLocationMarker.bindPopup('Your Location').openPopup();
                map.setView([coords.lat, coords.lng], 13);
            },
            err => {
                alert('Unable to retrieve your location: ' + err.message);
            },
            { enableHighAccuracy: true, timeout: 10000 }
        );
    }

    /**
     * Save current route
     */
    function saveRoute() {
        if (!state.origin || !state.destination) {
            alert('No route to save');
            return;
        }

        const name = prompt('Enter a name for this route:');
        if (!name) return;

        fetch('/reports/save-route/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCsrfToken(),
            },
            body: JSON.stringify({
                name,
                origin: state.origin,
                destination: state.destination,
            }),
        })
        .then(r => r.json())
        .then(data => {
            if (data.success) {
                alert('Route saved successfully!');
            } else {
                alert('Failed to save route: ' + (data.error || 'Unknown error'));
            }
        })
        .catch(err => alert('Error: ' + err.message));
    }

    /**
     * Get CSRF token from cookie
     */
    function getCsrfToken() {
        const name = 'csrftoken';
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.substring(0, name.length + 1) === (name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    }

    /**
     * Set origin from geocoded address
     */
    function setOriginFromAddress(address) {
        geocode(address, coords => {
            if (coords) {
                setOrigin(coords);
                map.setView([coords.lat, coords.lng], 13);
            }
        });
    }

    /**
     * Set destination from geocoded address
     */
    function setDestinationFromAddress(address) {
        geocode(address, coords => {
            if (coords) {
                setDestination(coords);
                map.setView([coords.lat, coords.lng], 13);
            }
        });
    }

    // Public API
    return {
        init,
        setOrigin,
        setDestination,
        setOriginFromAddress,
        setDestinationFromAddress,
        calculateRoute,
        clearRoute,
        loadRoadConditions,
        loadLandslideZones,
        toggleRoadConditions,
        toggleLandslides,
        locateUser,
        saveRoute,
        getState: () => ({ ...state }),
        getMap: () => map,
    };
})();

// Export for module systems
if (typeof module !== 'undefined' && module.exports) {
    module.exports = YATRA_MAP;
}