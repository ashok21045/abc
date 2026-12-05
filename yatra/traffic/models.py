"""
YATRA - Traffic Models
TrafficInfo model for per-road traffic level
"""
from django.db import models
from django.conf import settings


class TrafficInfo(models.Model):
    """
    Traffic Information per road
    Admin sets level: Low / Moderate / Heavy
    """
    LEVEL_CHOICES = [
        ('low', 'Low'),
        ('moderate', 'Moderate'),
        ('heavy', 'Heavy'),
    ]

    road = models.OneToOneField(
        'roads.Road',
        on_delete=models.CASCADE,
        related_name='traffic_records'
    )
    level = models.CharField(max_length=20, choices=LEVEL_CHOICES, default='low')
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='updated_traffic',
        limit_choices_to={'role': 'admin'}
    )
    updated_at = models.DateTimeField(auto_now=True)
    notes = models.TextField(blank=True, help_text='Additional notes about traffic conditions')

    class Meta:
        verbose_name_plural = 'Traffic Information'
        ordering = ['-updated_at']

    def __str__(self):
        return f"{self.road.name} - {self.get_level_display()}"

    @property
    def badge_class(self):
        """Bootstrap badge class for traffic level"""
        return {
            'low': 'bg-success',
            'moderate': 'bg-warning text-dark',
            'heavy': 'bg-danger',
        }.get(self.level, 'bg-secondary')