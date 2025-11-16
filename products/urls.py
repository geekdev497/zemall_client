from django.urls import path
from . import views

urlpatterns = [
    # Product browsing and search
    path('', views.product_list, name='product_list'),
    path('search/', views.product_search, name='product_search'),
    # path('category/<int:category_id>/', views.products_by_category, name='products_by_category'),

    # Product detail pages
    path('product/<int:product_id>/', views.product_detail, name='product_detail'),
    path('product/<int:product_id>/purchase/', views.purchase_product, name='purchase_product'),
    path('product/<int:product_id>/review/', views.add_review, name='add_review'),

    # Seller product management
    path('seller/products/', views.seller_products, name='seller_products'),
    path('seller/products/add/', views.add_product, name='add_product'),
    path('seller/products/<int:product_id>/edit/', views.edit_product, name='edit_product'),
    #path('seller/products/<int:product_id>/delete/', views.delete_product, name='delete_product'),
    #path('seller/products/<int:product_id>/toggle-active/', views.toggle_product_active, name='toggle_product_active'),

    # Seller transaction history
    path('seller/transactions/', views.seller_transactions, name='seller_transactions'),
    #path('seller/transactions/<int:order_id>/', views.transaction_detail, name='transaction_detail'),

    # Order management
    #path('orders/', views.user_orders, name='user_orders'),
    #path('orders/<int:order_id>/', views.order_detail, name='order_detail'),
    #path('orders/<int:order_id>/confirmation/', views.order_confirmation, name='order_confirmation'),
    #path('orders/<int:order_id>/cancel/', views.cancel_order, name='cancel_order'),

    # Review management
    #path('reviews/my-reviews/', views.user_reviews, name='user_reviews'),
    #path('reviews/<int:review_id>/edit/', views.edit_review, name='edit_review'),
    #path('reviews/<int:review_id>/delete/', views.delete_review, name='delete_review'),

    # Admin product management
    #path('admin/products/', views.admin_products, name='admin_products'),
    #path('admin/products/add/', views.admin_add_product, name='admin_add_product'),
    #path('admin/products/<int:product_id>/edit/', views.admin_edit_product, name='admin_edit_product'),
]
