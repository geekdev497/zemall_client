from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import render, get_object_or_404, redirect
from django.core.paginator import Paginator
from .models import Product, Review, Category, Order
from .forms import ProductForm, ReviewForm
import datetime
from zemall.decorators import seller_required, admin_required, customer_required


@login_required
def add_product(request):
    if request.user.user_type != 'seller':
        messages.error(request, 'Access denied. Seller account required.')
        return redirect('home')

    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save(commit=False)
            product.seller = request.user

            # Security: Validate price and stock
            if product.price <= 0:
                messages.error(request, 'Price must be greater than zero.')
                return render(request, 'products/add_product.html', {'form': form})

            if product.stock_quantity < 0:
                messages.error(request, 'Stock quantity cannot be negative.')
                return render(request, 'products/add_product.html', {'form': form})

            product.save()
            messages.success(request, 'Product added successfully!')
            return redirect('seller_products')
    else:
        form = ProductForm()

    return render(request, 'products/add_product.html', {
        'form': form,
        'title': 'Add New Product'
    })

@login_required
def seller_products(request):
    if request.user.user_type != 'seller':
        messages.error(request, 'Access denied. Seller account required.')
        return redirect('home')

    products = Product.objects.filter(seller=request.user).order_by('-created_at')
    return render(request, 'products/seller_products.html', {'products': products})

@login_required
def edit_product(request, product_id):
    if request.user.user_type != 'seller':
        messages.error(request, 'Access denied. Seller account required.')
        return redirect('home')

    product = get_object_or_404(Product, id=product_id, seller=request.user)

    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            # Security: Validate price and stock
            if form.cleaned_data['price'] <= 0:
                messages.error(request, 'Price must be greater than zero.')
                return render(request, 'products/edit_product.html', {'form': form, 'product': product})

            if form.cleaned_data['stock_quantity'] < 0:
                messages.error(request, 'Stock quantity cannot be negative.')
                return render(request, 'products/edit_product.html', {'form': form, 'product': product})

            form.save()
            messages.success(request, 'Product updated successfully!')
            return redirect('seller_products')
    else:
        form = ProductForm(instance=product)

    return render(request, 'products/edit_product.html', {
        'form': form,
        'product': product,
        'title': 'Edit Product'
    })

@login_required
def delete_product(request, product_id):
    if request.user.user_type != 'seller':
        messages.error(request, 'Access denied. Seller account required.')
        return redirect('home')

    product = get_object_or_404(Product, id=product_id, seller=request.user)

    if request.method == 'POST':
        product_name = product.name
        product.delete()
        messages.success(request, f'Product "{product_name}" deleted successfully!')

    return redirect('seller_products')

@login_required
def toggle_product_active(request, product_id):
    if request.user.user_type != 'seller':
        messages.error(request, 'Access denied. Seller account required.')
        return redirect('home')

    product = get_object_or_404(Product, id=product_id, seller=request.user)
    product.is_active = not product.is_active
    product.save()

    status = "activated" if product.is_active else "deactivated"
    messages.success(request, f'Product {status} successfully!')
    return redirect('seller_products')


# Your custom decorators here (as defined above)

def product_search(request):
    # Public view - no decorator needed
    query = request.GET.get('q', '')
    category_id = request.GET.get('category', '')

    products = Product.objects.filter(is_active=True)

    if query:
        products = products.filter(
            Q(name__icontains=query) |
            Q(description__icontains=query)
        )

    if category_id:
        products = products.filter(category_id=category_id)

    paginator = Paginator(products, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'products/search.html', {
        'page_obj': page_obj,
        'query': query,
        'categories': Category.objects.all()
    })

def product_list(request):
    # Public view - no decorator needed
    products = Product.objects.filter(is_active=True).order_by('-created_at')[:12]
    categories = Category.objects.all()
    return render(request, 'products/product_list.html', {
        'products': products,
        'categories': categories
    })

def product_detail(request, product_id):
    # Public view - no decorator needed
    product = get_object_or_404(Product, id=product_id, is_active=True)
    reviews = product.reviews.all().order_by('-created_at')

    return render(request, 'products/product_detail.html', {
        'product': product,
        'reviews': reviews
    })

@login_required
@seller_required
def seller_transactions(request):
    orders = Order.objects.filter(product__seller=request.user).order_by('-created_at')
    return render(request, 'products/seller_transactions.html', {'orders': orders})

@login_required
def purchase_product(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_active=True)

    if request.method == 'POST':
        quantity = int(request.POST.get('quantity', 1))

        # Security: Validate quantity
        if quantity <= 0 or quantity > product.stock_quantity:
            messages.error(request, 'Invalid quantity')
            return redirect('product_detail', product_id=product_id)

        # Create order
        total_price = product.price * quantity
        order = Order.objects.create(
            user=request.user,
            product=product,
            quantity=quantity,
            total_price=total_price,
            transaction_id=f"TX{datetime.datetime.now().strftime('%Y%m%d%H%M%S')}"
        )

        # Update stock
        product.stock_quantity -= quantity
        product.save()

        messages.success(request, 'Purchase successful!')
        return redirect('order_confirmation', order_id=order.id)

    return render(request, 'products/purchase.html', {'product': product})

@login_required
def add_review(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    # Security: Verify user purchased the product
    has_purchased = Order.objects.filter(
        user=request.user,
        product=product,
        status='completed'
    ).exists()

    if not has_purchased:
        messages.error(request, 'You can only review products you have purchased.')
        return redirect('product_detail', product_id=product_id)

    if request.method == 'POST':
        form = ReviewForm(request.POST, request.FILES)
        if form.is_valid():
            review = form.save(commit=False)
            review.product = product
            review.user = request.user
            review.is_verified_purchase = True
            review.save()
            messages.success(request, 'Review added successfully!')
            return redirect('product_detail', product_id=product_id)
    else:
        form = ReviewForm()

    return render(request, 'products/add_review.html', {'form': form, 'product': product})

@admin_required
def admin_products(request):
    products = Product.objects.all().order_by('-created_at')
    return render(request, 'products/admin_products.html', {'products': products})

@admin_required
def admin_add_product(request):
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save(commit=False)
            # Admin can assign any seller or set themselves as seller
            if not product.seller:
                product.seller = request.user
            product.save()
            messages.success(request, 'Product added successfully!')
            return redirect('admin_products')
    else:
        form = ProductForm()
    return render(request, 'products/admin_add_product.html', {'form': form})

# Helper function to get client IP
def get_client_ip(request):
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip

@login_required
def transaction_detail(request, order_id):
    if request.user.user_type != 'seller':
        messages.error(request, 'Access denied. Seller account required.')
        return redirect('home')

    order = get_object_or_404(Order, id=order_id, product__seller=request.user)
    return render(request, 'products/transaction_detail.html', {'order': order})
