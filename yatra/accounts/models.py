"""
YATRA - Accounts Models
Custom User model with email-based authentication and role field
"""
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from .managers import UserManager


class User(AbstractUser):
    """
    Custom User Model for YATRA
    - Email as unique identifier (USERNAME_FIELD)
    - Role field: 'user' (traveler) or 'admin'
    - Additional fields: phone, full_name
    """
    ROLE_CHOICES = [
        ('user', _('User')),       # Regular traveler
        ('admin', _('Admin')),     # System administrator
    ]

    # Remove username, use email instead
    username = None
    email = models.EmailField(_('email address'), unique=True)
    full_name = models.CharField(_('full name'), max_length=150)
    phone = models.CharField(_('phone number'), max_length=20, blank=True)
    role = models.CharField(
        _('role'),
        max_length=10,
        choices=ROLE_CHOICES,
        default='user',
        help_text=_('User role determines access level')
    )
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    is_active = models.BooleanField(_('active'), default=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['full_name']

    objects = UserManager()

    class Meta:
        verbose_name = _('user')
        verbose_name_plural = _('users')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['email']),
            models.Index(fields=['role']),
            models.Index(fields=['is_active']),
        ]

    def __str__(self):
        return f"{self.full_name} ({self.email})"

    def get_full_name(self):
        return self.full_name

    def get_short_name(self):
        return self.full_name.split()[0] if self.full_name else ''

    @property
    def is_admin_user(self):
        """Check if user has admin role"""
        return self.role == 'admin'

    @property
    def is_regular_user(self):
        """Check if user is a regular traveler"""
        return self.role == 'user'

    def save(self, *args, **kwargs):
        # Ensure email is lowercase
        if self.email:
            self.email = self.email.lower()
        super().save(*args, **kwargs)