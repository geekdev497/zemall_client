from django.urls import path
from . import views

urlpatterns = [
    # Analytics dashboards
    path('dashboard/', views.analytics_dashboard, name='analytics_dashboard'),
    path('user-activity/', views.user_activity_logs, name='user_activity_logs'),

    # Seller analytics
    path('seller/performance/', views.seller_performance, name='seller_performance'),
    path('seller/sales-report/', views.sales_report, name='sales_report'),
    path('seller/product-analytics/', views.product_analytics, name='product_analytics'),

    # Admin analytics
    path('admin/platform-overview/', views.platform_overview, name='platform_overview'),
    path('admin/user-growth/', views.user_growth_analytics, name='user_growth_analytics'),
    path('admin/sales-analytics/', views.sales_analytics, name='sales_analytics'),

    # Data export
    #path('export/user-activity/', views.export_user_activity, name='export_user_activity'),
    #path('export/sales-data/', views.export_sales_data, name='export_sales_data'),

    # API endpoints for charts
    path('api/user-registrations/', views.user_registrations_data, name='user_registrations_data'),
    path('api/sales-data/', views.sales_data_api, name='sales_data_api'),
    path('api/product-views/', views.product_views_data, name='product_views_data'),
]
