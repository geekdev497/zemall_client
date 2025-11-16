from django.contrib import admin
from .models import UserActivity, PageView

@admin.register(UserActivity)
class UserActivityAdmin(admin.ModelAdmin):
    list_display = ('user', 'activity_type', 'ip_address', 'timestamp')
    list_filter = ('activity_type', 'timestamp')
    search_fields = ('user__username', 'ip_address')
    readonly_fields = ('timestamp',)

    fieldsets = (
        ('Activity Information', {
            'fields': ('user', 'activity_type')
        }),
        ('Technical Details', {
            'fields': ('ip_address', 'user_agent')
        }),
        ('Additional Data', {
            'fields': ('details',),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('timestamp',)
        }),
    )

@admin.register(PageView)
class PageViewAdmin(admin.ModelAdmin):
    list_display = ('user', 'page_url', 'timestamp')
    list_filter = ('timestamp',)
    search_fields = ('user__username', 'page_url')
    readonly_fields = ('timestamp',)

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False
