from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.conf import settings
import bleach
from django.utils import timezone
from django.core.exceptions import ValidationError

class Category(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    
    def __str__(self):
        return self.name

class Product(models.Model):
    seller = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                             limit_choices_to={'user_type': 'seller'})
    name = models.CharField(max_length=200)
    description = models.TextField()
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0.01)],
        help_text="Price must be greater than 0"
    )
    category = models.ForeignKey('Category', on_delete=models.SET_NULL, null=True, blank=True)
    stock_quantity = models.PositiveIntegerField(default=0)
    image = models.ImageField(upload_to='product_images/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)

    def clean(self):
        # Security: Comprehensive validation
        errors = {}

        # Price validation
        if self.price is None:
            errors['price'] = 'Price is required.'
        elif self.price <= 0:
            errors['price'] = 'Price must be greater than zero.'
        elif self.price > 1000000:  # Reasonable maximum price
            errors['price'] = 'Price cannot exceed £1,000,000.'

        # Stock validation
        if self.stock_quantity is None:
            errors['stock_quantity'] = 'Stock quantity is required.'
        elif self.stock_quantity < 0:
            errors['stock_quantity'] = 'Stock quantity cannot be negative.'
        elif self.stock_quantity > 100000:  # Reasonable maximum stock
            errors['stock_quantity'] = 'Stock quantity cannot exceed 100,000.'

        # Name validation
        if not self.name or not self.name.strip():
            errors['name'] = 'Product name is required.'
        elif len(self.name.strip()) < 2:
            errors['name'] = 'Product name must be at least 2 characters long.'
        elif len(self.name.strip()) > 200:
            errors['name'] = 'Product name cannot exceed 200 characters.'

        # Description validation
        if not self.description or not self.description.strip():
            errors['description'] = 'Product description is required.'
        elif len(self.description.strip()) < 10:
            errors['description'] = 'Product description must be at least 10 characters long.'

        if errors:
            raise ValidationError(errors)

    def save(self, *args, **kwargs):
        # Run validation before saving
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Product'


        verbose_name_plural = 'Products'

class ProductImage(models.Model):
    product = models.ForeignKey(Product, related_name='additional_images', 
                              on_delete=models.CASCADE)
    image = models.ImageField(upload_to='product_images/')
    uploaded_at = models.DateTimeField(auto_now_add=True)

class Review(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, 
                              related_name='reviews')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    title = models.CharField(max_length=200)
    content = models.TextField()  # Will be sanitized before saving
    images = models.ManyToManyField(ProductImage, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_verified_purchase = models.BooleanField(default=False)
    
    def save(self, *args, **kwargs):
        # Security: Sanitize HTML content to prevent XSS
        allowed_tags = ['b', 'i', 'strong', 'em', 'ul', 'ol', 'li', 'p', 'br']
        allowed_attributes = {'*': ['style']}
        self.content = bleach.clean(
            self.content, 
            tags=allowed_tags, 
            attributes=allowed_attributes, 
            strip=True
        )
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"Review for {self.product.name} by {self.user.username}"

class Order(models.Model):
    ORDER_STATUS = (
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    )
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=ORDER_STATUS, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    transaction_id = models.CharField(max_length=100, unique=True)
