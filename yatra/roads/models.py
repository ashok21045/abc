"""
YATRA - Roads Models
Road, RoadCondition, LandslideZone
"""
from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from django.core.exceptions import ObjectDoesNotExist

class Road(models.Model):
    """
    Road/Highway Section model
    Represents a section of a Nepali highway
    """
    DISTRICTS = [
        ('kathmandu', 'Kathmandu'),
        ('lalitpur', 'Lalitpur'),
        ('bhaktapur', 'Bhaktapur'),
        ('chitwan', 'Chitwan'),
        ('kaski', 'Kaski (Pokhara)'),
        ('tanahun', 'Tanahun'),
        ('gorkha', 'Gorkha'),
        ('dhading', 'Dhading'),
        ('nawalparasi', 'Nawalparasi'),
        ('rupandehi', 'Rupandehi (Bhairahawa)'),
        ('kapilvastu', 'Kapilvastu'),
        ('palpa', 'Palpa'),
        ('butwal', 'Butwal'),
        ('baglung', 'Baglung'),
        ('sindhuli', 'Sindhuli'),
        ('makawanpur', 'Makawanpur'),
        ('kavre', 'Kavre'),
        ('sunsari', 'Sunsari'),
        ('morang', 'Morang'),
        ('jhapa', 'Jhapa'),
        ('other', 'Other'),
    ]

    name = models.CharField(
        max_length=200,
        unique=True,
        help_text='e.g., Narayanghat - Mugling Section'
    )
    highway_code = models.CharField(
        max_length=50,
        help_text='e.g., H04 (Prithvi Highway)'
    )
    start_point = models.CharField(max_length=200)
    end_point = models.CharField(max_length=200)
    district = models.CharField(max_length=100, choices=DISTRICTS)
    length_km = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        validators=[MinValueValidator(0.1), MaxValueValidator(2000)],
        help_text='Length in kilometers'
    )
    # Coordinates for map display (midpoint of the road section)
    latitude = models.DecimalField(
        max_digits=9, decimal_places=6,
        validators=[MinValueValidator(26.0), MaxValueValidator(31.0)],
        help_text='Midpoint latitude (Nepal: 26-31)'
    )
    longitude = models.DecimalField(
        max_digits=9, decimal_places=6,
        validators=[MinValueValidator(80.0), MaxValueValidator(89.0)],
        help_text='Midpoint longitude (Nepal: 80-89)'
    )
    # Optional: start/end coordinates for drawing route on map
    start_latitude = models.DecimalField(
        max_digits=9, decimal_places=6, null=True, blank=True
    )
    start_longitude = models.DecimalField(
        max_digits=9, decimal_places=6, null=True, blank=True
    )
    end_latitude = models.DecimalField(
        max_digits=9, decimal_places=6, null=True, blank=True
    )
    end_longitude = models.DecimalField(
        max_digits=9, decimal_places=6, null=True, blank=True
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = 'Roads'
        ordering = ['name']
        indexes = [
            models.Index(fields=['district']),
            models.Index(fields=['name']),
        ]

    def __str__(self):
        return f"{self.name} ({self.highway_code})"

    @property
    def current_condition(self):
        """Get the latest verified condition for this road"""
        return self.conditions.filter(is_verified=True).order_by('-reported_at').first()

    @property
    def latest_condition(self):
        """Latest condition (verified or not)"""
        return self.conditions.order_by('-reported_at').first()

    @property
    def current_traffic(self):
        """Get traffic information for this road"""
        try:
            return self.traffic_records
        except ObjectDoesNotExist:
            return None

    @property
    def active_alerts(self):
        """Active alerts for this road"""
        return self.alerts.filter(is_active=True).order_by('-created_at')

    @property
    def landslide_zones_active(self):
        """Active landslide zones on this road"""
        return self.landslide_zones.filter(status='active')


class RoadCondition(models.Model):
    """
    Road Condition record
    Each update stores status, description, expected reopen time, verifier
    """
    STATUS_CHOICES = [
        ('open', 'Open'),
        ('congested', 'Congested'),
        ('under_construction', 'Under Construction'),
        ('closed', 'Closed'),
        ('landslide', 'Landslide'),
    ]

    road = models.ForeignKey(
        Road,
        on_delete=models.CASCADE,
        related_name='conditions'
    )
    status = models.CharField(max_length=30, choices=STATUS_CHOICES)
    description = models.TextField(
        help_text='Details about the current condition'
    )
    reported_at = models.DateTimeField(default=timezone.now)
    expected_reopen = models.DateTimeField(
        null=True, blank=True,
        help_text='When the road is expected to reopen (if closed)'
    )
    verified_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='verified_conditions',
        limit_choices_to={'role': 'admin'}
    )
    is_verified = models.BooleanField(
        default=False,
        help_text='Has this condition been verified by an admin?'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = 'Road Conditions'
        ordering = ['-reported_at']
        indexes = [
            models.Index(fields=['road', '-reported_at']),
            models.Index(fields=['status']),
            models.Index(fields=['is_verified']),
        ]

    def __str__(self):
        return f"{self.road.name} - {self.get_status_display()} ({self.reported_at:%Y-%m-%d %H:%M})"

    @property
    def is_current(self):
        """Is this the latest verified condition for its road?"""
        latest = self.road.current_condition
        return latest == self


class LandslideZone(models.Model):
    """
    Landslide Zone model
    Specific locations prone to or currently affected by landslides
    """
    SEVERITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('monitoring', 'Under Monitoring'),
        ('cleared', 'Cleared'),
    ]

    road = models.ForeignKey(
        Road,
        on_delete=models.CASCADE,
        related_name='landslide_zones'
    )
    location_name = models.CharField(
        max_length=200,
        help_text='e.g., Kalikhola, Mugling Section'
    )
    latitude = models.DecimalField(
        max_digits=9, decimal_places=6,
        validators=[MinValueValidator(26.0), MaxValueValidator(31.0)]
    )
    longitude = models.DecimalField(
        max_digits=9, decimal_places=6,
        validators=[MinValueValidator(80.0), MaxValueValidator(89.0)]
    )
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = 'Landslide Zones'
        ordering = ['road', 'location_name']
        indexes = [
            models.Index(fields=['road']),
            models.Index(fields=['status']),
        ]

    def __str__(self):
        return f"{self.location_name} ({self.get_severity_display()})"