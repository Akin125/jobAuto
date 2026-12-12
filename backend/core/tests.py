from django.test import TestCase, override_settings
from django.urls import reverse
from .tasks import ping


class HealthCheckTests(TestCase):
    def test_health_endpoint_returns_ok(self):
        response = self.client.get(reverse("health-check"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})

    @override_settings(CELERY_TASK_ALWAYS_EAGER=True)
    def test_ping_celery_task(self):
        result = ping.delay("hello")
        self.assertEqual(result.get(), {"status": "ok", "message": "hello"})

