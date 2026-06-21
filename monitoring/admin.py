from django.contrib import admin

from .models import CheckResult, MonitoredEndpoint


@admin.register(MonitoredEndpoint)
class MonitoredEndpointAdmin(admin.ModelAdmin):
    list_display = ('name', 'url', 'is_active', 'created_at')


@admin.register(CheckResult)
class CheckResultAdmin(admin.ModelAdmin):
    list_display = (
        'endpoint',
        'checked_at',
        'status_code',
        'is_up',
        'response_time_ms',
    )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False
