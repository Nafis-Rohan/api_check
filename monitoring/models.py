from django.db import models


class MonitoredEndpoint(models.Model):
    HTTP_METHOD_CHOICES = [
        ('GET', 'GET'),
        ('POST', 'POST'),
        ('HEAD', 'HEAD'),
    ]

    name = models.CharField(max_length=255)
    url = models.URLField()
    http_method = models.CharField(
        max_length=10,
        choices=HTTP_METHOD_CHOICES,
        default='GET',
    )
    expected_status_code = models.IntegerField(default=200)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class CheckResult(models.Model):
    endpoint = models.ForeignKey(
        MonitoredEndpoint,
        related_name='checks',
        on_delete=models.CASCADE,
    )
    checked_at = models.DateTimeField(auto_now_add=True)
    status_code = models.IntegerField(null=True, blank=True)
    response_time_ms = models.IntegerField(null=True, blank=True)
    is_up = models.BooleanField(default=False)
    error_message = models.CharField(max_length=255, blank=True)

    def __str__(self):
        return f'{self.endpoint.name} @ {self.checked_at}'
