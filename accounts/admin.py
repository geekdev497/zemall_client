from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, SellerRequest

class CustomUserAdmin(UserAdmin):
    model = CustomUser
    list_display = ('username', 'email', 'user_type', 'is_active', 'date_joined')
    list_filter = ('user_type', 'is_active', 'is_staff', 'date_joined')
    search_fields = ('username', 'email', 'first_name', 'last_name')
    ordering = ('-date_joined',)

    fieldsets = UserAdmin.fieldsets + (
        ('Custom Fields', {
            'fields': ('user_type', 'phone_number')
        }),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Custom Fields', {
            'fields': ('email', 'user_type', 'phone_number')
        }),
    )

class SellerRequestAdmin(admin.ModelAdmin):
    list_display = ('user', 'business_name', 'status', 'requested_at', 'reviewed_by')
    list_filter = ('status', 'requested_at')
    search_fields = ('user__username', 'business_name', 'user__email')
    readonly_fields = ('requested_at', 'reviewed_at')
    list_editable = ('status',)

    fieldsets = (
        ('Application Details', {
            'fields': ('user', 'business_name', 'business_description')
        }),
        ('Review Information', {
            'fields': ('status', 'reviewed_by', 'admin_notes', 'requested_at', 'reviewed_at')
        }),
    )

    def get_readonly_fields(self, request, obj=None):
        # Make user field read-only when editing an existing object
        if obj:
            return self.readonly_fields + ('user',)
        return self.readonly_fields

    def save_model(self, request, obj, form, change):
        # Automatically set reviewed_by when status changes
        if change and 'status' in form.changed_data:
            obj.reviewed_by = request.user
        super().save_model(request, obj, form, change)


admin.site.register(CustomUser, CustomUserAdmin)
admin.site.register(SellerRequest, SellerRequestAdmin)
