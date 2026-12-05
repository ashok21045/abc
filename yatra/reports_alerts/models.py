"""
YATRA - Reports & Alerts Models
Report, Alert, SavedRoute
"""
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.conf import settings
from django.core.validators import FileExtensionValidator
from django.utils import timezone


def report_photo_upload_to(instance, filename):
    """Upload path for report photos"""
    return f'reports/{instance.user.id}/{timezone.now().strftime("%Y/%m/%d")}/{filename}'


class Report(models.Model):
    """
    User-submitted road report
    Status: Pending / Verified / Rejected
    """
    REPORT_TYPES = [
        ('condition', 'Road Condition'),
        ('traffic', 'Traffic'),
        ('landslide', 'Landslide'),
        ('hazard', 'Hazard/Obstruction'),
        ('other', 'Other'),
    ]

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('verified', 'Verified'),
        ('rejected', 'Rejected'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='reports'
    )
    road = models.ForeignKey(
        'roads.Road',
        on_delete=models.CASCADE,
        related_name='reports'
    )
    report_type = models.CharField(max_length=20, choices=REPORT_TYPES)
    description = models.TextField(help_text='Describe what you observed')
    photo = models.ImageField(
        upload_to=report_photo_upload_to,
        blank=True,
        null=True,
        validators=[FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png', 'webp'])],
        help_text='Optional photo (max 5MB, JPG/PNG/WebP)'
    )
    # Optional location on map (for more precise reporting)
    latitude = models.DecimalField(
        max_digits=9, decimal_places=6, null=True, blank=True,
        validators=[
            MinValueValidator(26.0),
            MaxValueValidator(31.0)
        ]
    )
    longitude = models.DecimalField(
        max_digits=9, decimal_places=6, null=True, blank=True,
        validators=[
            MinValueValidator(80.0),
            MaxValueValidator(89.0)
        ]
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_reports',
        limit_choices_to={'role': 'admin'}
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    admin_notes = models.TextField(blank=True, help_text='Admin notes on verification/rejection')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['road', '-created_at']),
            models.Index(fields=['status']),
        ]

    def __str__(self):
        return f"{self.road.name} - {self.get_report_type_display()} ({self.get_status_display()})"

    @property
    def badge_class(self):
        return {
            'pending': 'bg-warning text-dark',
            'verified': 'bg-success',
            'rejected': 'bg-danger',
        }.get(self.status, 'bg-secondary')


class Alert(models.Model):
    """
    Admin-published alert for specific roads
    Severity: Info / Warning / Critical
    """
    SEVERITY_CHOICES = [
        ('info', 'Info'),
        ('warning', 'Warning'),
        ('critical', 'Critical'),
    ]

    road = models.ForeignKey(
        'roads.Road',
        on_delete=models.CASCADE,
        related_name='alerts'
    )
    title = models.CharField(max_length=200)
    message = models.TextField()
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES, default='info')
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_alerts',
        limit_choices_to={'role': 'admin'}
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    expires_at = models.DateTimeField(null=True, blank=True, help_text='Optional expiry date')

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['road', 'is_active']),
            models.Index(fields=['severity']),
            models.Index(fields=['is_active']),
        ]

    def __str__(self):
        return f"{self.road.name} - {self.title} ({self.get_severity_display()})"

    @property
    def badge_class(self):
        return {
            'info': 'bg-info',
            'warning': 'bg-warning text-dark',
            'critical': 'bg-danger',
        }.get(self.severity, 'bg-secondary')

    @property
    def is_expired(self):
        if self.expires_at:
            return timezone.now() > self.expires_at
        return False


class SavedRoute(models.Model):
    """
    User's saved favorite routes
    """
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='saved_routes'
    )
    name = models.CharField(max_length=100, help_text='e.g., "Home to Office"')
    origin = models.JSONField(help_text='{lat, lng, name}')
    destination = models.JSONField(help_text='{lat, lng, name}')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', '-created_at']),
        ]

    def __str__(self):
        return f"{self.user.full_name} - {self.name}"

    @property
    def origin_name(self):
        return self.origin.get('name', 'Unknown') if isinstance(self.origin, dict) else 'Unknown'

    @property
    def destination_name(self):
        return self.destination.get('name', 'Unknown') if isinstance(self.destination, dict) else 'Unknown'