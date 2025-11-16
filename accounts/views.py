from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.views import PasswordChangeView, PasswordChangeDoneView
from .models import CustomUser, SellerRequest
from .forms import CustomUserCreationForm, UserProfileForm, SellerUpgradeForm, CustomPasswordChangeForm

def admin_required(function=None):
    actual_decorator = user_passes_test(
        lambda u: u.is_authenticated and u.is_admin()
    )
    if function:
        return actual_decorator(function)
    return actual_decorator

def seller_required(function=None):
    actual_decorator = user_passes_test(
        lambda u: u.is_authenticated and u.is_seller()
    )
    if function:
        return actual_decorator(function)
    return actual_decorator

def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Registration successful!')
            return redirect('home')
    else:
        form = CustomUserCreationForm()
    return render(request, 'accounts/register.html', {'form': form})

@login_required
def upgrade_to_seller(request):
    # Check if user is already a seller
    if request.user.user_type == 'seller':
        messages.info(request, 'You are already a seller!')
        return redirect('seller_dashboard')

    # Check if user already has a pending request
    if SellerRequest.objects.filter(user=request.user, status='pending').exists():
        messages.info(request, 'You already have a pending seller application.')
        return redirect('user_profile')

    if request.method == 'POST':
        form = SellerUpgradeForm(request.POST)
        if form.is_valid():
            # Create seller request
            seller_request = form.save(commit=False)
            seller_request.user = request.user
            seller_request.status = 'pending'
            seller_request.save()

            messages.success(request,
                'Your request to become a seller has been submitted for admin approval. '
                'You will be notified once it\'s reviewed.'
            )
            return redirect('user_profile')
    else:
        form = SellerUpgradeForm()

    return render(request, 'accounts/upgrade_seller.html', {'form': form})


@login_required
def seller_dashboard(request):
    if request.user.user_type != 'seller':
        messages.error(request, 'Access denied. Seller account required.')
        return redirect('home')

    from products.models import Product, Order
    from django.db.models import Count, Sum

    # Seller statistics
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

    # Recent orders
    recent_orders = Order.objects.filter(
        product__seller=request.user
    ).select_related('product', 'user').order_by('-created_at')[:5]

    # Recent activities
    from analytics.models import UserActivity
    recent_activities = UserActivity.objects.filter(
        user=request.user
    ).order_by('-timestamp')[:5]

    return render(request, 'accounts/seller_dashboard.html', {
        'total_products': total_products,
        'total_sales': total_sales,
        'total_revenue': total_revenue,
        'pending_orders': pending_orders,
        'recent_orders': recent_orders,
        'recent_activities': recent_activities,
    })

@login_required
def admin_dashboard(request):
    if request.user.user_type != 'admin':
        messages.error(request, 'Access denied. Administrator account required.')
        return redirect('home')

    from products.models import Product, Order
    from django.db.models import Count

    # Admin statistics
    users_count = CustomUser.objects.count()
    products_count = Product.objects.count()
    orders_count = Order.objects.count()
    pending_requests = SellerRequest.objects.filter(approved=False).count()

    # User type breakdown
    customers_count = CustomUser.objects.filter(user_type='customer').count()
    sellers_count = CustomUser.objects.filter(user_type='seller').count()
    admins_count = CustomUser.objects.filter(user_type='admin').count()

    return render(request, 'accounts/admin_dashboard.html', {
        'users_count': users_count,
        'products_count': products_count,
        'orders_count': orders_count,
        'pending_requests': pending_requests,
        'customers_count': customers_count,
        'sellers_count': sellers_count,
        'admins_count': admins_count,
    })


@login_required
def manage_seller_requests(request):
    if request.user.user_type != 'admin':
        messages.error(request, 'Access denied. Administrator account required.')
        return redirect('home')

    pending_requests = SellerRequest.objects.filter(status='pending').select_related('user')
    return render(request, 'accounts/manage_requests.html', {'requests': pending_requests})


from django.contrib.auth.views import PasswordChangeView, PasswordChangeDoneView
from django.shortcuts import get_object_or_404

class CustomPasswordChangeView(PasswordChangeView):
    template_name = 'accounts/password_change.html'

class CustomPasswordChangeDoneView(PasswordChangeDoneView):
    template_name = 'accounts/password_change_done.html'

@login_required
def user_profile(request):
    return render(request, 'accounts/profile.html')

@login_required
def edit_profile(request):
    if request.method == 'POST':
        form = UserProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('user_profile')
    else:
        form = UserProfileForm(instance=request.user)
    return render(request, 'accounts/edit_profile.html', {'form': form})

@login_required
def manage_users(request):
    users = CustomUser.objects.all().order_by('-date_joined')
    return render(request, 'accounts/manage_users.html', {'users': users})

@login_required
def toggle_user_active(request, user_id):
    user = get_object_or_404(CustomUser, id=user_id)
    user.is_active = not user.is_active
    user.save()

    action = "activated" if user.is_active else "deactivated"
    messages.success(request, f'User {user.username} has been {action}.')
    return redirect('manage_users')

@login_required
def change_user_role(request, user_id):
    user = get_object_or_404(CustomUser, id=user_id)
    if request.method == 'POST':
        new_role = request.POST.get('user_type')
        user.user_type = new_role
        user.save()
        messages.success(request, f'User {user.username} role updated to {new_role}.')
    return redirect('manage_users')

@login_required
def approve_seller_request(request, request_id):
    if request.user.user_type != 'admin':
        messages.error(request, 'Access denied. Administrator account required.')
        return redirect('home')

    seller_request = get_object_or_404(SellerRequest, id=request_id, approved=False)

    # Upgrade user to seller
    user = seller_request.user
    user.user_type = 'seller'
    user.save()

    # Mark request as approved
    seller_request.approved = True
    seller_request.reviewed_by = request.user
    seller_request.save()

    messages.success(request, f'Successfully approved seller request for {user.username}.')
    return redirect('manage_seller_requests')

@login_required
def reject_seller_request(request, request_id):
    if request.user.user_type != 'admin':
        messages.error(request, 'Access denied. Administrator account required.')
        return redirect('home')

    seller_request = get_object_or_404(SellerRequest, id=request_id, approved=False)
    username = seller_request.user.username
    seller_request.delete()

    messages.success(request, f'Seller request for {username} has been rejected.')
    return redirect('manage_seller_requests')


