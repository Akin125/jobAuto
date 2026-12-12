from django.core.exceptions import ValidationError
from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient
from apps.candidates.models import Profile
from apps.jobs.models import Job
from .models import Application


class StatusChangeTests(TestCase):
    def setUp(self):
        self.job = Job.objects.create(
            source="test", external_id="1", title="Engineer",
            company="Test", link="https://example.com/job",
        )
        self.application = Application.objects.create(job=self.job)

    def test_valid_status_change(self):
        self.application.change_status(Application.APPROVED)
        self.assertEqual(self.application.status, Application.APPROVED)
        self.assertEqual(self.application.status_history.count(), 1)

    def test_invalid_status_change(self):
        with self.assertRaises(ValidationError):
            self.application.change_status(Application.APPLIED)


class ApplicationApiTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="owner",
            password="long-test-password-2026",
        )
        self.job = Job.objects.create(
            source="test", external_id="api-1", title="Django Engineer",
            company="Example", link="https://example.com/job",
            description="Build Django services",
        )
        self.application = Application.objects.create(
            job=self.job,
            match_score=85,
            cv_text="Original CV",
            cover_letter="Original cover letter",
        )
        self.client = APIClient()

    def test_api_requires_authentication(self):
        response = self.client.get("/api/applications/")
        self.assertEqual(response.status_code, 401)

    def test_login_returns_jwt_pair(self):
        response = self.client.post(
            "/api/auth/login/",
            {"username": "owner", "password": "long-test-password-2026"},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {response.data['access']}")
        protected = self.client.get("/api/applications/")
        self.assertEqual(protected.status_code, 200)

    def test_application_list_filter_and_edit(self):
        self.client.force_authenticate(self.user)
        response = self.client.get("/api/applications/?status=pending_review")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)

        response = self.client.patch(
            f"/api/applications/{self.application.pk}/",
            {"cover_letter": "Edited letter", "notes": "Review"},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.application.refresh_from_db()
        self.assertEqual(self.application.cover_letter, "Edited letter")
        self.assertEqual(self.application.notes, "Review")

    def test_status_change_records_history_and_rejects_invalid_transition(self):
        self.client.force_authenticate(self.user)
        response = self.client.post(
            f"/api/applications/{self.application.pk}/status/",
            {"status": Application.APPROVED},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.application.status_history.count(), 1)

        response = self.client.post(
            f"/api/applications/{self.application.pk}/status/",
            {"status": Application.OFFER},
            format="json",
        )
        self.assertEqual(response.status_code, 400)

    def test_profile_can_be_created_and_updated(self):
        self.client.force_authenticate(self.user)
        response = self.client.patch(
            "/api/profile/",
            {"name": "Owner", "skills": ["Python"], "minimum_score": 75},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Profile.objects.get().skills, ["Python"])
        self.assertEqual(response.data["minimum_score"], 75)

    def test_profile_rejects_unsupported_filters(self):
        self.client.force_authenticate(self.user)
        response = self.client.patch(
            "/api/profile/",
            {"minimum_score": 101, "daily_target": 21, "enabled_sites": ["Unknown"]},
            format="json",
        )
        self.assertEqual(response.status_code, 400)

    def test_dashboard_returns_zero_counts_for_empty_statuses(self):
        self.client.force_authenticate(self.user)
        response = self.client.get("/api/applications/dashboard/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["pending_review"], 1)
        self.assertEqual(response.data["approved"], 0)

    def test_cv_pdf_download_returns_pdf_bytes(self):
        self.client.force_authenticate(self.user)
        response = self.client.get(
            f"/api/applications/{self.application.pk}/download/cv.pdf/"
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "application/pdf")
        self.assertTrue(b"%PDF" in b"".join(response.streaming_content))

    def test_cv_pdf_download_wraps_long_unbroken_lines(self):
        self.application.cv_text = "First line\nSecond line\n" + "A" * 1000
        self.application.save(update_fields=["cv_text"])
        self.client.force_authenticate(self.user)

        response = self.client.get(
            f"/api/applications/{self.application.pk}/download/cv.pdf/"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "application/pdf")
        self.assertTrue(b"%PDF" in b"".join(response.streaming_content))
