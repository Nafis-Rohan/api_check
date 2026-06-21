from unittest.mock import MagicMock, patch

import requests
from django.conf import settings
from django.test import Client, TestCase

from monitoring.models import CheckResult, MonitoredEndpoint
from monitoring.services import check_endpoint


class ModelTests(TestCase):
    def test_monitored_endpoint_creation(self):
        endpoint = MonitoredEndpoint.objects.create(
            name='Test API',
            url='https://example.com',
        )
        self.assertEqual(endpoint.name, 'Test API')
        self.assertEqual(endpoint.http_method, 'GET')
        self.assertTrue(endpoint.is_active)

    def test_check_result_creation(self):
        endpoint = MonitoredEndpoint.objects.create(
            name='Test API',
            url='https://example.com',
        )
        result = CheckResult.objects.create(
            endpoint=endpoint,
            status_code=200,
            response_time_ms=100,
            is_up=True,
        )
        self.assertTrue(result.is_up)
        self.assertEqual(result.endpoint, endpoint)


class CheckEndpointTests(TestCase):
    def setUp(self):
        self.endpoint = MonitoredEndpoint.objects.create(
            name='Test API',
            url='https://example.com',
            expected_status_code=200,
        )

    @patch('monitoring.services.requests.request')
    def test_successful_check(self, mock_request):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_request.return_value = mock_response

        result = check_endpoint(self.endpoint)

        self.assertTrue(result.is_up)
        self.assertEqual(result.status_code, 200)
        self.assertIsNotNone(result.response_time_ms)

    @patch('monitoring.services.requests.request')
    def test_connection_error(self, mock_request):
        mock_request.side_effect = requests.exceptions.ConnectionError(
            'Connection failed'
        )

        result = check_endpoint(self.endpoint)

        self.assertFalse(result.is_up)
        self.assertIn('Connection failed', result.error_message)


class APITests(TestCase):
    def setUp(self):
        self.client = Client()

    def test_get_endpoints_returns_200(self):
        response = self.client.get('/api/endpoints/')
        self.assertEqual(response.status_code, 200)

    def test_post_without_staff_returns_403(self):
        response = self.client.post(
            '/api/endpoints/',
            {'name': 'Test', 'url': 'https://example.com'},
            content_type='application/json',
        )
        self.assertEqual(response.status_code, 403)

    def test_run_checks_wrong_key_returns_403(self):
        response = self.client.post(
            '/api/run-checks/',
            HTTP_X_RUNNER_KEY='wrong-key',
        )
        self.assertEqual(response.status_code, 403)

    def test_run_checks_correct_key_returns_200(self):
        response = self.client.post(
            '/api/run-checks/',
            HTTP_X_RUNNER_KEY=settings.RUN_CHECKS_SECRET_KEY,
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn('checked', response.json())
