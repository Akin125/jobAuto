from django.test import SimpleTestCase
from apps.jobs.sources import _arbeitnow, _jobicy, _remotive


class SourceNormalizationTests(SimpleTestCase):
    def test_remotive_listing_is_normalized(self):
        job = _remotive({
            "id": 9,
            "title": "Python Engineer",
            "company_name": "Example",
            "candidate_required_location": "Worldwide",
            "url": "https://example.com/job",
            "description": "<p>Build Python services</p>",
            "publication_date": "2026-12-01T10:00:00",
            "job_type": "full_time",
        })
        self.assertEqual(job["source"], "Remotive")
        self.assertEqual(job["external_id"], "9")
        self.assertEqual(job["job_type"], "full_time")
        self.assertEqual(job["description"], "Build Python services")
        self.assertIsNotNone(job["posted_at"])

    def test_jobicy_salary_fields_are_retained(self):
        job = _jobicy({
            "id": 10,
            "jobTitle": "Engineer",
            "companyName": "Example",
            "url": "https://example.com/job",
            "salaryMin": 80000,
            "salaryMax": 100000,
            "salaryCurrency": "USD",
            "salaryPeriod": "year",
            "jobType": ["Full-time"],
        })
        self.assertIn("USD", job["salary"])
        self.assertIn("year", job["salary"])
        self.assertEqual(job["job_type"], "Full-time")

    def test_arbeitnow_remote_flag_is_normalized(self):
        job = _arbeitnow({
            "slug": "python-role",
            "title": "Python Engineer",
            "company_name": "Example",
            "url": "https://example.com/job",
            "remote": True,
        })
        self.assertEqual(job["remote_scope"], "Remote")
