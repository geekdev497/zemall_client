from django.contrib.auth.decorators import user_passes_test
from django.core.exceptions import PermissionDenied
from functools import wraps

def seller_required(view_func=None):
    """
    Decorator that checks if the user is a seller.
    """
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                from django.shortcuts import redirect
                return redirect('login')
            if not request.user.user_type == 'seller':
                from django.contrib import messages
                messages.error(request, "Access denied. Seller account required.")
                from django.shortcuts import redirect
                return redirect('home')
            return view_func(request, *args, **kwargs)
        return _wrapped_view

    if view_func:
        return decorator(view_func)
    return decorator

def admin_required(view_func=None):
    """
    Decorator that checks if the user is an admin.
    """
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                from django.shortcuts import redirect
                return redirect('login')
            if not request.user.user_type == 'admin':
                from django.contrib import messages
                messages.error(request, "Access denied. Administrator account required.")
                from django.shortcuts import redirect
                return redirect('home')
            return view_func(request, *args, **kwargs)
        return _wrapped_view

    if view_func:
        return decorator(view_func)
    return decorator

def customer_required(view_func=None):
    """
    Decorator that checks if the user is a customer.
    """
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                from django.shortcuts import redirect
                return redirect('login')
            if not request.user.user_type == 'customer':
                from django.contrib import messages
                messages.error(request, "Access denied. Customer account required.")
                from django.shortcuts import redirect
                return redirect('home')
            return view_func(request, *args, **kwargs)
        return _wrapped_view

    if view_func:
        return decorator(view_func)
    return decorator
