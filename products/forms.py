from django import forms
from .models import Product, Review, Category
from django.core.exceptions import ValidationError

class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['name', 'description', 'price', 'category', 'stock_quantity', 'image']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter product name'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Describe your product in detail'
            }),
            'price': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0.01',
                'placeholder': '0.00'
            }),
            'category': forms.Select(attrs={'class': 'form-control'}),
            'stock_quantity': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0',
                'placeholder': '0'
            }),
            'image': forms.FileInput(attrs={'class': 'form-control'}),
        }
        help_texts = {
            'price': 'Enter price in GBP. Must be greater than £0.00',
            'stock_quantity': 'Number of items available for sale',
            'image': 'Recommended size: 500x500 pixels',
        }

    def clean_price(self):
        price = self.cleaned_data.get('price')
        if price is None:
            raise ValidationError("Price is required.")
        if price <= 0:
            raise ValidationError("Price must be greater than zero.")
        if price > 1000000:
            raise ValidationError("Price cannot exceed £1,000,000.")
        return price

    def clean_stock_quantity(self):
        stock_quantity = self.cleaned_data.get('stock_quantity')
        if stock_quantity is None:
            raise ValidationError("Stock quantity is required.")
        if stock_quantity < 0:
            raise ValidationError("Stock quantity cannot be negative.")
        if stock_quantity > 100000:
            raise ValidationError("Stock quantity cannot exceed 100,000.")
        return stock_quantity

    def clean_name(self):
        name = self.cleaned_data.get('name', '').strip()
        if not name:
            raise ValidationError("Product name is required.")
        if len(name) < 2:
            raise ValidationError("Product name must be at least 2 characters long.")
        if len(name) > 200:
            raise ValidationError("Product name cannot exceed 200 characters.")
        return name

    def clean_description(self):
        description = self.cleaned_data.get('description', '').strip()
        if not description:
            raise ValidationError("Product description is required.")
        if len(description) < 10:
            raise ValidationError("Product description must be at least 10 characters long.")
        return description

class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['rating', 'title', 'content']
        widgets = {
            'content': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'You can use basic formatting: **bold**, *italic*, bullet points'
            }),
            'rating': forms.RadioSelect(choices=[(i, i) for i in range(1, 6)]),
        }
