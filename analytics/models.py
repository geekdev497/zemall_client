from django.db import models
from django.conf import settings
from django.utils import timezone

class UserActivity(models.Model):
    ACTIVITY_TYPES = (
        ('page_view', 'Page View'),
        ('product_view', 'Product View'),
        ('search', 'Search'),
        ('purchase', 'Purchase'),
        ('review', 'Review'),
        ('shopping_cart', 'Shopping Cart'),
        ('authentication', 'Authentication'),
        ('profile_view', 'Profile View'),
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='activities'
    )
    activity_type = models.CharField(max_length=20, choices=ACTIVITY_TYPES)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    timestamp = models.DateTimeField(default=timezone.now)
    details = models.JSONField(default=dict, blank=True)  # Additional context

    class Meta:
        verbose_name = 'User Activity'
        verbose_name_plural = 'User Activities'
        indexes = [
            models.Index(fields=['user', 'timestamp']),
            models.Index(fields=['activity_type', 'timestamp']),
            models.Index(fields=['timestamp']),
        ]
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.user.username} - {self.get_activity_type_display()} - {self.timestamp.strftime('%Y-%m-%d %H:%M')}"

class PageView(models.Model):
    """Simplified model for basic page view tracking"""
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,  # Allow for anonymous users
        blank=True
    )
    page_url = models.CharField(max_length=500)
    session_key = models.CharField(max_length=100, blank=True)
    timestamp = models.DateTimeField(default=timezone.now)
    ip_address = models.GenericIPAddressField(null=True, blank=True)

    class Meta:
        indexes = [
            models.Index(fields=['user', 'timestamp']),
            models.Index(fields=['page_url', 'timestamp']),
        ]
        ordering = ['-timestamp']

    def __str__(self):
        username = self.user.username if self.user else 'Anonymous'
        return f"{username} - {self.page_url}"

class AnalyticsMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        # Log activity for authenticated users
        if request.user.is_authenticated:
            self.log_activity(request)

        return response

    def log_activity(self, request):
        from .models import UserActivity

        activity_type = self.get_activity_type(request)
        if activity_type:
            UserActivity.objects.create(
                user=request.user,
                activity_type=activity_type,
                ip_address=self.get_client_ip(request),
                user_agent=request.META.get('HTTP_USER_AGENT', ''),
                details=self.get_activity_details(request)
            )

    def get_activity_type(self, request):
        path = request.path
        if '/product/' in path and request.method == 'GET':
            return 'product_view'
        elif '/search' in path:
            return 'search'
        elif '/purchase' in path and request.method == 'POST':
            return 'purchase'
        elif '/review' in path and request.method == 'POST':
            return 'review'
        return 'page_view'

    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip

    def get_activity_details(self, request):
        details = {'path': request.path, 'method': request.method}

        # Add relevant data based on activity type
        if 'product' in request.path:
            details['product_id'] = request.resolver_match.kwargs.get('product_id')
        elif 'search' in request.path:
            details['query'] = request.GET.get('q', '')

        return details
