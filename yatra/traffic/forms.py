"""
YATRA - Traffic Forms
"""
from django import forms
from django.core.exceptions import ValidationError
from .models import TrafficInfo


class TrafficInfoForm(forms.ModelForm):
    """
    Form for updating traffic info (Admin only)
    """
    class Meta:
        model = TrafficInfo
        fields = ['road', 'level', 'notes']
        widgets = {
            'road': forms.Select(attrs={'class': 'form-select'}),
            'level': forms.Select(attrs={'class': 'form-select'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Additional notes about traffic conditions...'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Only show roads without traffic info when creating new
        if not self.instance.pk:
            from roads.models import Road
            self.fields['road'].queryset = Road.objects.exclude(
                traffic_records__isnull=False
            ).order_by('name')
        else:
            self.fields['road'].disabled = True

    def clean_notes(self):
        notes = self.cleaned_data.get('notes', '').strip()
        if len(notes) > 500:
            raise ValidationError('Notes cannot exceed 500 characters')
        return notes