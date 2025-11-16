from django.contrib.auth.models import AbstractUser
from django.db import models
from django.conf import settings

class CustomUser(AbstractUser):
    USER_TYPES = (
        ('customer', 'Customer'),
        ('seller', 'Seller'),
        ('admin', 'Administrator'),
    )
    
    user_type = models.CharField(max_length=20, choices=USER_TYPES, default='customer')
    phone_number = models.CharField(max_length=15, blank=True)
    date_joined = models.DateTimeField(auto_now_add=True)
    is_verified = models.BooleanField(default=False)
    
    def upgrade_to_seller(self):
        if self.user_type == 'customer':
            self.user_type = 'seller'
            self.save()
    
    def is_seller(self):
        return self.user_type == 'seller'
    
    def is_admin(self):
        return self.user_type == 'admin'

    def is_customer(self):
        return self.user_type == 'customer'

class SellerRequest(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    )

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    business_name = models.CharField(max_length=100)
    business_description = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    requested_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_requests'
    )
    admin_notes = models.TextField(blank=True, help_text="Admin notes for the request")

    class Meta:
        verbose_name = 'Seller Request'
        verbose_name_plural = 'Seller Requests'
        ordering = ['-requested_at']

    def __str__(self):
        return f"Seller Request - {self.user.username} - {self.status}"

    def approve(self, admin_user):
        """Approve the seller request"""
        self.status = 'approved'
        self.reviewed_by = admin_user
        self.reviewed_at = models.DateTimeField(auto_now=True)
        self.save()

        # Upgrade user to seller
        self.user.user_type = 'seller'
        self.user.save()

    def reject(self, admin_user, notes=""):
        """Reject the seller request"""
        self.status = 'rejected'
        self.reviewed_by = admin_user
        self.reviewed_at = models.DateTimeField(auto_now=True)
        self.admin_notes = notes
        self.save()
