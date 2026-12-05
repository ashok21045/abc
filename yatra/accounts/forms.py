"""
YATRA - Accounts Forms
Registration, Login, Profile and Password forms
"""
from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm, PasswordChangeForm
from django.contrib.auth import password_validation
from django.core.exceptions import ValidationError
from .models import User


class UserRegistrationForm(UserCreationForm):
    """
    Form for user registration
    """
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'your.email@example.com',
            'autofocus': True
        }),
        help_text='Enter a valid email address'
    )
    full_name = forms.CharField(
        required=True,
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ram Bahadur Shrestha'
        }),
        help_text='Your full name as it appears on ID'
    )
    phone = forms.CharField(
        required=False,
        max_length=20,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '+977 98XXXXXXXX'
        }),
        help_text='Optional. Used for important alerts'
    )
    password1 = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter a strong password'
        }),
        help_text=password_validation.password_validators_help_text_html()
    )
    password2 = forms.CharField(
        label='Confirm Password',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Re-enter password'
        })
    )

    class Meta:
        model = User
        fields = ('email', 'full_name', 'phone', 'password1', 'password2')

    def clean_email(self):
        """Check for duplicate email (case-insensitive)"""
        email = self.cleaned_data.get('email', '').lower().strip()
        if User.objects.filter(email__iexact=email).exists():
            raise ValidationError('This email is already registered. Please use a different email or login.')
        return email

    def clean_full_name(self):
        """Validate full name"""
        full_name = self.cleaned_data.get('full_name', '').strip()
        if len(full_name) < 3:
            raise ValidationError('Full name must be at least 3 characters long')
        return full_name

    def clean_phone(self):
        """Validate phone number (Nepali format)"""
        phone = self.cleaned_data.get('phone', '').strip()
        if phone:
            # Remove common separators
            digits = phone.replace('+', '').replace('-', '').replace(' ', '')
            if not digits.isdigit():
                raise ValidationError('Phone number can only contain digits, +, - and spaces')
            if len(digits) < 10 or len(digits) > 15:
                raise ValidationError('Phone number must be 10-15 digits')
        return phone

    def save(self, commit=True):
        """Save the user with hashed password and 'user' role"""
        user = super().save(commit=False)
        user.email = self.cleaned_data['email'].lower()
        user.full_name = self.cleaned_data['full_name']
        user.phone = self.cleaned_data.get('phone', '')
        user.role = 'user'  # Default role - admin is created via seed command only
        if commit:
            user.save()
        return user


class UserLoginForm(AuthenticationForm):
    """
    Form for user login using email
    """
    username = forms.EmailField(
        label='Email',
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'your.email@example.com',
            'autofocus': True
        })
    )
    password = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your password'
        })
    )

    error_messages = {
        'invalid_login': 'Invalid email or password. Please try again.',
        'inactive': 'This account is deactivated. Please contact support.',
    }


class UserProfileForm(forms.ModelForm):
    """
    Form for editing user profile
    """
    class Meta:
        model = User
        fields = ('full_name', 'phone')
        widgets = {
            'full_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Your full name'
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '+977 98XXXXXXXX'
            }),
        }

    def clean_full_name(self):
        full_name = self.cleaned_data.get('full_name', '').strip()
        if len(full_name) < 3:
            raise ValidationError('Full name must be at least 3 characters long')
        return full_name

    def clean_phone(self):
        phone = self.cleaned_data.get('phone', '').strip()
        if phone:
            digits = phone.replace('+', '').replace('-', '').replace(' ', '')
            if not digits.isdigit():
                raise ValidationError('Phone number can only contain digits, +, - and spaces')
            if len(digits) < 10 or len(digits) > 15:
                raise ValidationError('Phone number must be 10-15 digits')
        return phone


class ChangePasswordForm(PasswordChangeForm):
    """
    Form for changing password with Bootstrap styling
    """
    old_password = forms.CharField(
        label='Current Password',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter current password'
        })
    )
    new_password1 = forms.CharField(
        label='New Password',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter new password'
        }),
        help_text=password_validation.password_validators_help_text_html()
    )
    new_password2 = forms.CharField(
        label='Confirm New Password',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Re-enter new password'
        })
    )