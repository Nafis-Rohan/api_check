from rest_framework import serializers

from .models import CheckResult, MonitoredEndpoint


class MonitoredEndpointSerializer(serializers.ModelSerializer):
    uptime_percentage = serializers.SerializerMethodField()

    class Meta:
        model = MonitoredEndpoint
        fields = '__all__'

    def get_uptime_percentage(self, obj):
        checks = list(obj.checks.order_by('-checked_at')[:50])
        if not checks:
            return None
        successful = sum(1 for check in checks if check.is_up)
        return (successful / len(checks)) * 100


class CheckResultSerializer(serializers.ModelSerializer):
    class Meta:
        model = CheckResult
        fields = '__all__'
