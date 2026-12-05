"""
YATRA - Roads Forms
"""
from django import forms
from django.core.exceptions import ValidationError
from .models import Road, RoadCondition, LandslideZone
from accounts.models import User


class RoadForm(forms.ModelForm):
    """
    Form for creating/editing roads (Admin only)
    """
    class Meta:
        model = Road
        fields = [
            'name', 'highway_code', 'start_point', 'end_point',
            'district', 'length_km',
            'latitude', 'longitude',
            'start_latitude', 'start_longitude',
            'end_latitude', 'end_longitude',
            'is_active'
        ]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Narayanghat - Mugling Section'}),
            'highway_code': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., H04'}),
            'start_point': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Narayanghat'}),
            'end_point': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Mugling'}),
            'district': forms.Select(attrs={'class': 'form-select'}),
            'length_km': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0.1', 'placeholder': '36.5'}),
            'latitude': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.000001', 'placeholder': '27.9523'}),
            'longitude': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.000001', 'placeholder': '84.4200'}),
            'start_latitude': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.000001', 'placeholder': '27.9800'}),
            'start_longitude': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.000001', 'placeholder': '84.4300'}),
            'end_latitude': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.000001', 'placeholder': '27.9200'}),
            'end_longitude': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.000001', 'placeholder': '84.4100'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def clean_name(self):
        name = self.cleaned_data.get('name', '').strip()
        if len(name) < 5:
            raise ValidationError('Road name must be at least 5 characters')
        return name

    def clean_highway_code(self):
        code = self.cleaned_data.get('highway_code', '').strip().upper()
        if not code:
            raise ValidationError('Highway code is required')
        return code


class RoadConditionForm(forms.ModelForm):
    """
    Form for updating road condition (Admin only)
    """
    class Meta:
        model = RoadCondition
        fields = ['status', 'description', 'expected_reopen']
        widgets = {
            'status': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Describe the current road condition, cause, and any additional details...'}),
            'expected_reopen': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
        }

    def __init__(self, *args, **kwargs):
        self.road = kwargs.pop('road', None)
        super().__init__(*args, **kwargs)

    def clean_description(self):
        desc = self.cleaned_data.get('description', '').strip()
        if len(desc) < 10:
            raise ValidationError('Description must be at least 10 characters')
        return desc

    def save(self, commit=True):
        instance = super().save(commit=False)
        if self.road:
            instance.road = self.road
        if commit:
            instance.save()
        return instance


class RoadConditionUpdateForm(forms.Form):
    """
    Simplified form for quick condition updates from road list
    """
    STATUS_CHOICES = RoadCondition.STATUS_CHOICES
    status = forms.ChoiceField(choices=STATUS_CHOICES, widget=forms.Select(attrs={'class': 'form-select form-select-sm'}))
    description = forms.CharField(widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Brief description'}))
    expected_reopen = forms.DateTimeField(required=False, widget=forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}))


class LandslideZoneForm(forms.ModelForm):
    """
    Form for managing landslide zones (Admin only)
    """
    class Meta:
        model = LandslideZone
        fields = ['location_name', 'latitude', 'longitude', 'severity', 'status', 'description']
        widgets = {
            'location_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Kalikhola, km 15'}),
            'latitude': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.000001', 'placeholder': '27.9523'}),
            'longitude': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.000001', 'placeholder': '84.4200'}),
            'severity': forms.Select(attrs={'class': 'form-select'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Additional details about the landslide zone...'}),
        }

    def clean_location_name(self):
        name = self.cleaned_data.get('location_name', '').strip()
        if len(name) < 3:
            raise ValidationError('Location name must be at least 3 characters')
        return name


class RoadFilterForm(forms.Form):
    """
    Form for filtering roads on public road list page
    """
    STATUS_CHOICES = [('', 'All Status')] + list(RoadCondition.STATUS_CHOICES)
    DISTRICT_CHOICES = [('', 'All Districts')] + list(Road.DISTRICTS)

    search = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Search by name, highway code...'})
    )
    status = forms.ChoiceField(
        choices=STATUS_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    district = forms.ChoiceField(
        choices=DISTRICT_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )