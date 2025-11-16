from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm, PasswordChangeForm
from django.core.exceptions import ValidationError
from django.utils.html import strip_tags
from .models import CustomUser, SellerRequest

class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={
        'class': 'form-control',
        'placeholder': 'Enter your email address'
    }))
    phone_number = forms.CharField(max_length=15, required=False, widget=forms.TextInput(attrs={
        'class': 'form-control',
        'placeholder': 'Optional phone number'
    }))

    class Meta:
        model = CustomUser
        fields = ('username', 'email', 'phone_number', 'password1', 'password2')
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Choose a username'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Add Bootstrap classes to all fields
        for field_name in self.fields:
            if field_name not in ['username', 'email', 'phone_number']:
                self.fields[field_name].widget.attrs['class'] = 'form-control'

    def clean_username(self):
        username = self.cleaned_data['username']
        # Security: Strip HTML tags to prevent XSS
        username = strip_tags(username).strip()
        if len(username) < 3:
            raise ValidationError("Username must be at least 3 characters long.")
        return username

    def clean_email(self):
        email = self.cleaned_data['email']
        # Security: Basic email validation
        if CustomUser.objects.filter(email=email).exists():
            raise ValidationError("A user with this email already exists.")
        return email

class CustomUserChangeForm(UserChangeForm):
    class Meta:
        model = CustomUser
        fields = ('username', 'email', 'phone_number', 'first_name', 'last_name')
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'phone_number': forms.TextInput(attrs={'class': 'form-control'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Remove the password field from the form
        self.fields.pop('password', None)

class UserProfileForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ('first_name', 'last_name', 'email', 'phone_number')
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'phone_number': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def clean_phone_number(self):
        phone_number = self.cleaned_data['phone_number']
        if phone_number and not phone_number.replace('+', '').replace(' ', '').isdigit():
            raise ValidationError("Please enter a valid phone number.")
        return phone_number

class SellerUpgradeForm(forms.ModelForm):
    agree_terms = forms.BooleanField(
        required=True,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        error_messages={'required': 'You must agree to the terms and conditions.'}
    )

    class Meta:
        model = SellerRequest
        fields = ['business_name', 'business_description', 'agree_terms']
        widgets = {
            'business_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your business name'
            }),
            'business_description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Briefly describe your business or products you plan to sell'
            }),
        }
        labels = {
            'business_name': 'Business Name',
            'business_description': 'Business Description',
        }
        help_texts = {
            'business_name': 'The name that will be displayed to customers.',
            'business_description': 'Tell us about your business and what products you plan to sell.',
        }

    def clean_business_name(self):
        business_name = self.cleaned_data['business_name']
        # Security: Strip HTML tags and validate
        business_name = strip_tags(business_name).strip()
        if len(business_name) < 2:
            raise ValidationError("Business name must be at least 2 characters long.")
        if len(business_name) > 100:
            raise ValidationError("Business name cannot exceed 100 characters.")
        return business_name

    def clean_business_description(self):
        description = self.cleaned_data['business_description']
        # Security: Sanitize input and validate length
        description = strip_tags(description).strip()
        if len(description) < 10:
            raise ValidationError("Please provide a more detailed business description (at least 10 characters).")
        if len(description) > 1000:
            raise ValidationError("Business description cannot exceed 1000 characters.")
        return description

class CustomPasswordChangeForm(PasswordChangeForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Add Bootstrap classes to all fields
        for field_name in self.fields:
            self.fields[field_name].widget.attrs['class'] = 'form-control'

class AdminUserManagementForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ('username', 'email', 'user_type', 'is_active')
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'user_type': forms.Select(attrs={'class': 'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

class SellerRequestReviewForm(forms.ModelForm):
    class Meta:
        model = SellerRequest
        fields = ('status', 'admin_notes')
        widgets = {
            'status': forms.Select(attrs={'class': 'form-control'}),
            'admin_notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Optional notes for the applicant...'
            }),
        }
        labels = {
            'status': 'Decision',
            'admin_notes': 'Admin Notes',
        }
