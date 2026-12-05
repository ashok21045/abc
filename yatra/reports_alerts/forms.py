"""
YATRA - Reports & Alerts Forms
"""
from django import forms
from django.core.exceptions import ValidationError
from .models import Report, Alert, SavedRoute
from roads.models import Road


class ReportForm(forms.ModelForm):
    """
    Form for submitting a road report (User)
    """
    class Meta:
        model = Report
        fields = ['road', 'report_type', 'description', 'photo', 'latitude', 'longitude']
        widgets = {
            'road': forms.Select(attrs={'class': 'form-select'}),
            'report_type': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Describe what you observed in detail...'}),
            'photo': forms.ClearableFileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
            'latitude': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.000001', 'placeholder': '27.7172'}),
            'longitude': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.000001', 'placeholder': '85.3240'}),
        }

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        # Only show active roads
        self.fields['road'].queryset = Road.objects.filter(is_active=True).order_by('name')

    def clean_description(self):
        desc = self.cleaned_data.get('description', '').strip()
        if len(desc) < 20:
            raise ValidationError('Description must be at least 20 characters')
        return desc

    def clean_photo(self):
        photo = self.cleaned_data.get('photo')
        if photo:
            # Check file size (5MB)
            if photo.size > 5 * 1024 * 1024:
                raise ValidationError('Photo size must be less than 5MB')
            # Check file type
            allowed_types = ['image/jpeg', 'image/png', 'image/webp']
            if photo.content_type not in allowed_types:
                raise ValidationError('Only JPG, PNG, and WebP images are allowed')
        return photo

    def clean(self):
        cleaned_data = super().clean()
        lat = cleaned_data.get('latitude')
        lon = cleaned_data.get('longitude')

        # If one coordinate provided, both must be provided
        if (lat is None) != (lon is None):
            raise ValidationError('Both latitude and longitude must be provided together')

        return cleaned_data


class ReportReviewForm(forms.ModelForm):
    """
    Form for admin to review/verify/reject a report
    """
    class Meta:
        model = Report
        fields = ['status', 'admin_notes']
        widgets = {
            'status': forms.Select(attrs={'class': 'form-select'}),
            'admin_notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Notes on verification/rejection...'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Limit status choices for review
        self.fields['status'].choices = [
            ('verified', 'Verified'),
            ('rejected', 'Rejected'),
        ]


class AlertForm(forms.ModelForm):
    """
    Form for creating/editing alerts (Admin)
    """
    class Meta:
        model = Alert
        fields = ['road', 'title', 'message', 'severity', 'expires_at']
        widgets = {
            'road': forms.Select(attrs={'class': 'form-select'}),
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Road Closed Due to Landslide'}),
            'message': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Detailed alert message...'}),
            'severity': forms.Select(attrs={'class': 'form-select'}),
            'expires_at': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
        }

    def clean_title(self):
        title = self.cleaned_data.get('title', '').strip()
        if len(title) < 5:
            raise ValidationError('Title must be at least 5 characters')
        return title

    def clean_message(self):
        message = self.cleaned_data.get('message', '').strip()
        if len(message) < 10:
            raise ValidationError('Message must be at least 10 characters')
        return message


class SavedRouteForm(forms.ModelForm):
    """
    Form for saving a route (User)
    """
    class Meta:
        model = SavedRoute
        fields = ['name', 'origin', 'destination']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Home to Office'}),
            'origin': forms.HiddenInput(),
            'destination': forms.HiddenInput(),
        }

    def clean_name(self):
        name = self.cleaned_data.get('name', '').strip()
        if len(name) < 3:
            raise ValidationError('Name must be at least 3 characters')
        # Check for duplicate name for this user
        if self.instance.user and SavedRoute.objects.filter(
            user=self.instance.user, name=name
        ).exclude(pk=self.instance.pk).exists():
            raise ValidationError('You already have a saved route with this name')
        return name