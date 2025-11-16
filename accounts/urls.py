from django.urls import path
from . import views

urlpatterns = [
    # User registration and profiles
    path('register/', views.register, name='register'),
    path('profile/', views.user_profile, name='user_profile'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),

    # Seller management
    path('upgrade-seller/', views.upgrade_to_seller, name='upgrade_seller'),
    path('seller-dashboard/', views.seller_dashboard, name='seller_dashboard'),
    path('seller/requests/', views.manage_seller_requests, name='manage_seller_requests'),
    path('seller/request/approve/<int:request_id>/', views.approve_seller_request, name='approve_seller_request'),
    path('seller/request/reject/<int:request_id>/', views.reject_seller_request, name='reject_seller_request'),

    # Admin management
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin/users/', views.manage_users, name='manage_users'),
    path('admin/user/<int:user_id>/toggle-active/', views.toggle_user_active, name='toggle_user_active'),
    path('admin/user/<int:user_id>/change-role/', views.change_user_role, name='change_user_role'),

    # Password management
    path('password-change/', views.CustomPasswordChangeView.as_view(), name='password_change'),
    path('password-change/done/', views.CustomPasswordChangeDoneView.as_view(), name='password_change_done'),
]
