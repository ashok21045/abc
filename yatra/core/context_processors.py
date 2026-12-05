"""
YATRA - Context Processors
Provides global template context variables
"""
from django.conf import settings


def global_context(request):
    """
    Add global context variables to all templates
    """
    return {
        'YATRA_SETTINGS': settings.YATRA,
        'DEBUG': settings.DEBUG,
    }