import time

import requests

from .models import CheckResult


def check_endpoint(endpoint):
    start = time.time()
    status_code = None
    response_time_ms = None
    is_up = False
    error_message = ''

    try:
        response = requests.request(
            endpoint.http_method,
            endpoint.url,
            timeout=10,
        )
        response_time_ms = int((time.time() - start) * 1000)
        status_code = response.status_code
        is_up = status_code == endpoint.expected_status_code
    except requests.exceptions.RequestException as exc:
        response_time_ms = int((time.time() - start) * 1000)
        error_message = str(exc)[:255]
        is_up = False

    return CheckResult.objects.create(
        endpoint=endpoint,
        status_code=status_code,
        response_time_ms=response_time_ms,
        is_up=is_up,
        error_message=error_message,
    )
