import json
import os
from types import SimpleNamespace
from unittest.mock import patch
from django.test import SimpleTestCase
from apps.ai.client import AIClient


def completion(content):
    return SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(content=content))]
    )


class AIClientTests(SimpleTestCase):
    def setUp(self):
        self.environment = patch.dict(os.environ, {"NVIDIA_API_KEY": "test-key"})
        self.environment.start()
        self.addCleanup(self.environment.stop)
        self.client = AIClient()

    def test_score_job_parses_and_bounds_score(self):
        response = completion(json.dumps({
            "score": 120,
            "strengths": ["Python"],
            "gaps": [],
            "nigeria_applicable": True,
        }))
        with patch.object(self.client.client.chat.completions, "create", return_value=response):
            result = self.client.score_job({"skills": ["Python"]}, {"title": "Engineer"})
        self.assertEqual(result["score"], 100)
        self.assertTrue(result["nigeria_applicable"])

    def test_invalid_ai_json_is_reported(self):
        with (
            patch.object(self.client.client.chat.completions, "create", return_value=completion("not json")),
            patch("apps.ai.client.time.sleep"),
        ):
            with self.assertRaisesRegex(ValueError, "valid JSON"):
                self.client.score_job({}, {})

    def test_score_requires_explicit_applicability_boolean(self):
        response = completion(json.dumps({"score": 80, "strengths": [], "gaps": []}))
        with patch.object(self.client.client.chat.completions, "create", return_value=response):
            with self.assertRaisesRegex(ValueError, "nigeria_applicable"):
                self.client.score_job({}, {})
