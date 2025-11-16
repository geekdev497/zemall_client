from django.utils import timezone
from .models import UserActivity
import json

def get_client_ip(request):
    """
    Get the client's IP address from the request
    """
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip

class AnalyticsMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Code to be executed for each request before the view is called
        response = self.get_response(request)

        # Log activity for authenticated users only (to avoid spam)
        if request.user.is_authenticated:
            self.log_user_activity(request)

        return response

    def log_user_activity(self, request):
        """
        Log user activity to the database
        """
        try:
            activity_type = self.determine_activity_type(request)
            if activity_type:
                UserActivity.objects.create(
                    user=request.user,
                    activity_type=activity_type,
                    ip_address=get_client_ip(request),
                    user_agent=request.META.get('HTTP_USER_AGENT', ''),
                    details=self.get_activity_details(request, activity_type)
                )
        except Exception as e:
            # Log the error but don't break the application
            print(f"Error logging activity: {e}")

    def determine_activity_type(self, request):
        """
        Determine the type of activity based on the request
        """
        path = request.path
        method = request.method

        # Product-related activities
        if '/product/' in path and method == 'GET':
            return 'product_view'
        elif '/search' in path and method == 'GET':
            return 'search'
        elif '/purchase' in path and method == 'POST':
            return 'purchase'
        elif '/review' in path and method == 'POST':
            return 'review'
        elif any(pattern in path for pattern in ['/add-to-cart', '/checkout']):
            return 'shopping_cart'

        # Account-related activities
        elif any(pattern in path for pattern in ['/login', '/register']):
            return 'authentication'
        elif '/profile' in path:
            return 'profile_view'

        # Default activity type for other authenticated requests
        return 'page_view'

    def get_activity_details(self, request, activity_type):
        """
        Get additional details for the activity based on type
        """
        details = {
            'path': request.path,
            'method': request.method,
            'timestamp': timezone.now().isoformat()
        }

        # Add specific details based on activity type
        if activity_type == 'product_view':
            # Extract product ID from URL if possible
            product_id = None
            if '/product/' in request.path:
                try:
                    # Simple extraction - you might need to adjust based on your URL patterns
                    parts = request.path.split('/')
                    if 'product' in parts:
                        idx = parts.index('product')
                        if idx + 1 < len(parts):
                            product_id = parts[idx + 1]
                except:
                    pass
            if product_id:
                details['product_id'] = product_id

        elif activity_type == 'search':
            details['query'] = request.GET.get('q', '')
            details['category'] = request.GET.get('category', '')

        elif activity_type == 'purchase':
            # Note: Be careful not to log sensitive payment information
            details['items_count'] = request.POST.get('quantity', 1)

        elif activity_type == 'review':
            details['action'] = 'review_submission'

        return details
