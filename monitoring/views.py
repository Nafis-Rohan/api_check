from django.conf import settings
from django.shortcuts import get_object_or_404, render
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import CheckResult, MonitoredEndpoint
from .permissions import IsStaffOrReadOnly
from .serializers import CheckResultSerializer, MonitoredEndpointSerializer
from .services import check_endpoint


def _uptime_percentage(endpoint):
    checks = list(endpoint.checks.order_by('-checked_at')[:50])
    if not checks:
        return None
    successful = sum(1 for check in checks if check.is_up)
    return (successful / len(checks)) * 100


class MonitoredEndpointViewSet(viewsets.ModelViewSet):
    queryset = MonitoredEndpoint.objects.all()
    serializer_class = MonitoredEndpointSerializer
    permission_classes = [IsStaffOrReadOnly]

    @action(detail=True, methods=['get'])
    def stats(self, request, pk=None):
        endpoint = self.get_object()
        checks = list(endpoint.checks.order_by('-checked_at')[:50])
        last_check = endpoint.checks.order_by('-checked_at').first()

        uptime_percentage = None
        average_response_time_ms = None
        if checks:
            uptime_percentage = (
                sum(1 for check in checks if check.is_up) / len(checks)
            ) * 100
            response_times = [
                check.response_time_ms
                for check in checks
                if check.response_time_ms is not None
            ]
            if response_times:
                average_response_time_ms = sum(response_times) / len(response_times)

        return Response({
            'uptime_percentage': uptime_percentage,
            'average_response_time_ms': average_response_time_ms,
            'last_check_status': last_check.is_up if last_check else None,
            'last_checked_at': last_check.checked_at if last_check else None,
        })


class CheckResultViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = CheckResult.objects.all()
    serializer_class = CheckResultSerializer
    permission_classes = [IsStaffOrReadOnly]


class RunChecksView(APIView):
    authentication_classes = []
    permission_classes = []

    def post(self, request):
        key = request.headers.get('X-RUNNER-KEY', '')
        if key != settings.RUN_CHECKS_SECRET_KEY:
            return Response(status=403)

        endpoints = MonitoredEndpoint.objects.filter(is_active=True)
        count = 0
        for endpoint in endpoints:
            check_endpoint(endpoint)
            count += 1

        return Response({'checked': count})


def dashboard_list(request):
    endpoints = MonitoredEndpoint.objects.all().order_by('name')
    endpoint_data = []

    for endpoint in endpoints:
        last_check = endpoint.checks.order_by('-checked_at').first()
        endpoint_data.append({
            'endpoint': endpoint,
            'last_check': last_check,
            'uptime_percentage': _uptime_percentage(endpoint),
        })

    return render(request, 'monitoring/dashboard_list.html', {
        'endpoint_data': endpoint_data,
    })


def dashboard_detail(request, pk):
    endpoint = get_object_or_404(MonitoredEndpoint, pk=pk)
    chart_checks = list(endpoint.checks.order_by('-checked_at')[:50])
    chart_checks.reverse()
    recent_checks = endpoint.checks.order_by('-checked_at')[:20]

    chart_labels = [
        check.checked_at.strftime('%Y-%m-%d %H:%M')
        for check in chart_checks
    ]
    chart_data = [
        check.response_time_ms if check.response_time_ms is not None else 0
        for check in chart_checks
    ]

    return render(request, 'monitoring/dashboard_detail.html', {
        'endpoint': endpoint,
        'recent_checks': recent_checks,
        'chart_labels': chart_labels,
        'chart_data': chart_data,
        'uptime_percentage': _uptime_percentage(endpoint),
    })
