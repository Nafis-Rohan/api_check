from django.core.management.base import BaseCommand

from monitoring.models import MonitoredEndpoint
from monitoring.services import check_endpoint


class Command(BaseCommand):
    help = 'Run health checks for all active monitored endpoints'

    def handle(self, *args, **options):
        endpoints = MonitoredEndpoint.objects.filter(is_active=True)
        checked = 0
        up = 0

        for endpoint in endpoints:
            result = check_endpoint(endpoint)
            checked += 1
            if result.is_up:
                up += 1
            status = 'UP' if result.is_up else 'DOWN'
            self.stdout.write(
                f'{endpoint.name}: {status} '
                f'(status={result.status_code}, {result.response_time_ms}ms)'
            )

        self.stdout.write(
            self.style.SUCCESS(
                f'Checked {checked} endpoint(s): {up} up, {checked - up} down'
            )
        )
