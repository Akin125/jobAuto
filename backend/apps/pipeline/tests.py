from django.test import TestCase
from apps.candidates.models import Profile
from apps.jobs.models import Job
from apps.applications.models import Application
from apps.pipeline.processing import process_job
from apps.pipeline.fact_check import fact_check_cv, validate_cv_facts


class FakeAIClient:
    def __init__(self):
        self.cv_attempts = 0

    def score_job(self, profile, job):
        return {
            "score": 90,
            "strengths": ["Python"],
            "gaps": [],
            "nigeria_applicable": True,
        }

    def generate_cv_facts(self, profile, job, score, retry=False):
        self.cv_attempts += 1
        if not retry:
            return {
                "summary": "Invented experience",
                "skills": [],
                "experience": [],
                "projects": [],
                "education": [],
            }
        return {
            "summary": profile["summary"],
            "skills": profile["skills"],
            "experience": [],
            "projects": [],
            "education": [],
        }

    def generate_cover_letter(self, profile, job, score):
        return " ".join(["Profile-aligned application statement."] * 90)


class PipelineProcessingTests(TestCase):
    def setUp(self):
        self.profile = Profile.objects.create(
            name="Owner",
            summary="Python developer",
            skills=["Python"],
            minimum_score=70,
        )
        self.job = Job.objects.create(
            source="test",
            external_id="pipeline-1",
            title="Python Engineer",
            company="Example",
            description="Build Python apps",
            link="https://example.com/job",
        )

    def test_unverified_cv_facts_are_retried_before_application_creation(self):
        ai = FakeAIClient()
        result = process_job(self.job, self.profile, ai)
        self.assertEqual(result["status"], "created")
        self.assertEqual(ai.cv_attempts, 2)
        application = Application.objects.get(pk=result["application_id"])
        self.assertTrue(application.fact_check_ok)
        self.assertIn("Python developer", application.cv_text)
        self.assertEqual(len(application.cover_letter.split()), 270)

    def test_invalid_facts_and_numbers_are_detected(self):
        facts = {
            "summary": "Unsupported experience",
            "skills": ["Python"],
            "experience": [],
            "projects": [],
            "education": [],
        }
        self.assertIn("Unverified summary fact: Unsupported experience", validate_cv_facts(facts, self.profile))
        self.assertIn("Unverified number in CV: 15", fact_check_cv("15 years", self.profile))
