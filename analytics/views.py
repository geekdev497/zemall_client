from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.http import JsonResponse
from .models import UserActivity
from products.models import Order, Product
from accounts.models import CustomUser
from django.db.models import Count, Sum, Q
from datetime import datetime, timedelta
import json
from zemall.decorators import seller_required, admin_required, customer_required


@login_required
def analytics_dashboard(request):
    """Main analytics dashboard"""
    # Recent activities for the current user
    recent_activities = UserActivity.objects.filter(
        user=request.user
    ).select_related('user').order_by('-timestamp')[:10]

    context = {
        'recent_activities': recent_activities,
    }

    # Seller-specific analytics
    if hasattr(request.user, 'user_type') and request.user.user_type == 'seller':
        total_products = Product.objects.filter(seller=request.user).count()
        total_sales = Order.objects.filter(
            product__seller=request.user,
            status='completed'
        ).count()
        total_revenue = Order.objects.filter(
            product__seller=request.user,
            status='completed'
        ).aggregate(total=Sum('total_price'))['total'] or 0
        pending_orders = Order.objects.filter(
            product__seller=request.user,
            status='pending'
        ).count()

        context.update({
            'total_products': total_products,
            'total_sales': total_sales,
            'total_revenue': total_revenue,
            'pending_orders': pending_orders,
        })

    # Admin-specific analytics
    elif hasattr(request.user, 'user_type') and request.user.user_type == 'admin':
        total_users = CustomUser.objects.count()
        total_products = Product.objects.count()
        total_orders = Order.objects.count()
        active_users = CustomUser.objects.filter(is_active=True).count()

        context.update({
            'total_users': total_users,
            'total_products': total_products,
            'total_orders': total_orders,
            'active_users': active_users,
        })

    return render(request, 'analytics/dashboard.html', context)

@login_required
def user_activity_logs(request):
    activities = UserActivity.objects.filter(user=request.user).order_by('-timestamp')
    return render(request, 'analytics/user_activity.html', {'activities': activities})

@login_required
def platform_overview(request):
    """Admin platform overview"""
    if not hasattr(request.user, 'user_type') or request.user.user_type != 'admin':
        return render(request, 'error.html', {'message': 'Access denied. Admin account required.'})

    # Basic platform statistics
    user_stats = CustomUser.objects.aggregate(
        total=Count('id'),
        sellers=Count('id', filter=Q(user_type='seller')),
        customers=Count('id', filter=Q(user_type='customer')),
        admins=Count('id', filter=Q(user_type='admin'))
    )

    product_stats = Product.objects.aggregate(
        total=Count('id'),
        active=Count('id', filter=Q(is_active=True))
    )

    order_stats = Order.objects.aggregate(
        total=Count('id'),
        completed=Count('id', filter=Q(status='completed')),
        pending=Count('id', filter=Q(status='pending'))
    )

    return render(request, 'analytics/platform_overview.html', {
        'user_stats': user_stats,
        'product_stats': product_stats,
        'order_stats': order_stats,
    })

# API endpoints for charts and data
@login_required
def user_registrations_data(request):
    """API endpoint for user registration data (admin only)"""
    if not hasattr(request.user, 'user_type') or request.user.user_type != 'admin':
        return JsonResponse({'error': 'Access denied'}, status=403)

    # Last 30 days of user registrations
    thirty_days_ago = datetime.now() - timedelta(days=30)
    data = CustomUser.objects.filter(
        date_joined__gte=thirty_days_ago
    ).extra({
        'date': "date(date_joined)"
    }).values('date').annotate(
        count=Count('id')
    ).order_by('date')

    return JsonResponse(list(data), safe=False)


@login_required
@seller_required
def seller_performance(request):
    # Sales data for the last 30 days
    thirty_days_ago = datetime.now() - timedelta(days=30)

    sales_data = Order.objects.filter(
        product__seller=request.user,
        created_at__gte=thirty_days_ago,
        status='completed'
    ).extra({
        'date': "date(created_at)"
    }).values('date').annotate(
        total_sales=Count('id'),
        total_revenue=Sum('total_price')
    ).order_by('date')

    top_products = Product.objects.filter(
        seller=request.user
    ).annotate(
        total_sold=Count('order')
    ).order_by('-total_sold')[:5]

    return render(request, 'analytics/seller_performance.html', {
        'sales_data': list(sales_data),
        'top_products': top_products,
    })

@login_required
@seller_required
def sales_report(request):
    orders = Order.objects.filter(
        product__seller=request.user,
        status='completed'
    ).order_by('-created_at')

    return render(request, 'analytics/sales_report.html', {'orders': orders})

@login_required
@seller_required
def product_analytics(request):
    products = Product.objects.filter(seller=request.user).annotate(
        total_views=Count('useractivity', filter=Q(useractivity__activity_type='product_view')),
        total_sales=Count('order', filter=Q(order__status='completed')),
        total_revenue=Sum('order__total_price', filter=Q(order__status='completed'))
    )

    return render(request, 'analytics/product_analytics.html', {'products': products})

@login_required
def sales_data_api(request):
    """API endpoint for sales data"""
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Authentication required'}, status=401)

    # Filter based on user role
    query = Order.objects.filter(status='completed')

    if hasattr(request.user, 'user_type'):
        if request.user.user_type == 'seller':
            query = query.filter(product__seller=request.user)
        elif request.user.user_type == 'customer':
            query = query.filter(user=request.user)
        # Admin can see all data

    # Last 30 days of sales
    thirty_days_ago = datetime.now() - timedelta(days=30)
    data = query.filter(
        created_at__gte=thirty_days_ago
    ).extra({
        'date': "date(created_at)"
    }).values('date').annotate(
        revenue=Sum('total_price'),
        orders=Count('id')
    ).order_by('date')

    return JsonResponse(list(data), safe=False)


@admin_required
def user_growth_analytics(request):
    users_by_type = CustomUser.objects.values('user_type').annotate(
        count=Count('id')
    )

    return render(request, 'analytics/user_growth.html', {
        'users_by_type': users_by_type,
    })

@admin_required
def sales_analytics(request):
    total_revenue = Order.objects.filter(status='completed').aggregate(
        total=Sum('total_price')
    )['total'] or 0

    orders_by_status = Order.objects.values('status').annotate(
        count=Count('id')
    )

    return render(request, 'analytics/sales_analytics.html', {
        'total_revenue': total_revenue,
        'orders_by_status': orders_by_status,
    })

# API endpoints for chart
@login_required
def product_views_data(request):
    if not request.user.is_seller():
        return JsonResponse({'error': 'Access denied'}, status=403)

    data = UserActivity.objects.filter(
        activity_type='product_view',
        details__product_id__in=Product.objects.filter(seller=request.user).values_list('id', flat=True)
    ).extra({
        'date': "date(timestamp)"
    }).values('date').annotate(
        views=Count('id')
    ).order_by('date')[:30]

    return JsonResponse(list(data), safe=False)
