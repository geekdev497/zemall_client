from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import TemplateView
from django.contrib.auth import views as auth_views

urlpatterns = [
    # Admin site
    path('admin/', admin.site.urls),

    # Home page
    path('', TemplateView.as_view(template_name='home.html'), name='home'),

    # Authentication URLs (using Django's built-in views with custom templates)
    path('accounts/', include('accounts.urls')),

    # Products and e-commerce functionality
    path('products/', include('products.urls')),

    # Analytics dashboard
    path('analytics/', include('analytics.urls')),

    # Django auth URLs for login/logout
    path('login/', auth_views.LoginView.as_view(template_name='accounts/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='home'), name='logout'),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# Custom admin site titles
admin.site.site_header = "Zemall Administration"
admin.site.site_title = "Zemall Admin Portal"
admin.site.index_title = "Welcome to Zemall Admin Portal"
