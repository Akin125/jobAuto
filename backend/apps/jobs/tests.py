from datetime import timedelta
from types import SimpleNamespace
from unittest.mock import patch
from django.test import TestCase
from django.utils import timezone
from apps.candidates.models import Profile
from apps.jobs.collection import collect_jobs
from apps.jobs.filters import passes_profile_filters


class JobFilterTests(TestCase):
    def setUp(self):
        self.profile = Profile.objects.create(name="Owner")
        self.job = SimpleNamespace(
            title="Python Engineer",
            company="Good Company",
            location="Nigeria",
            remote_scope="Remote",
            job_type="Full-time",
            seniority="Mid",
            salary="$3,000/month",
            description="Build Python and React applications",
            posted_at=timezone.now(),
            source="test",
        )

    def test_title_filter(self):
        self.profile.job_titles = ["Django Developer"]
        allowed, reasons = passes_profile_filters(self.job, self.profile)
        self.assertFalse(allowed)
        self.assertIn("job title", reasons)

    def test_must_have_keyword_and_avoid_word_filters(self):
        self.profile.must_have_keywords = ["Go"]
        self.assertIn("must-have keyword", passes_profile_filters(self.job, self.profile)[1])
        self.profile.must_have_keywords = []
        self.profile.avoid_words = ["React"]
        self.assertIn("avoid word", passes_profile_filters(self.job, self.profile)[1])

    def test_work_type_and_allowed_location_filters(self):
        self.job.remote_scope = "Hybrid"
        self.assertIn("work type", passes_profile_filters(self.job, self.profile)[1])
        self.job.remote_scope = "Remote"
        self.profile.allowed_locations = ["United States"]
        self.assertIn("allowed location", passes_profile_filters(self.job, self.profile)[1])

    def test_job_type_seniority_and_company_filters(self):
        self.profile.job_types = ["Contract"]
        self.profile.seniority = ["Senior"]
        self.profile.companies_to_avoid = ["Good Company"]
        reasons = passes_profile_filters(self.job, self.profile)[1]
        self.assertIn("job type", reasons)
        self.assertIn("seniority", reasons)
        self.assertIn("company", reasons)

    def test_salary_and_posted_date_filters(self):
        self.profile.minimum_salary = 4000
        self.profile.posted_within_days = 7
        self.job.posted_at = timezone.now() - timedelta(days=10)
        reasons = passes_profile_filters(self.job, self.profile)[1]
        self.assertIn("minimum salary", reasons)
        self.assertIn("posted date", reasons)

    def test_unqualified_salary_is_not_assumed_monthly(self):
        self.profile.minimum_salary = 4000
        self.job.salary = "USD 50000-70000"
        self.assertNotIn("minimum salary", passes_profile_filters(self.job, self.profile)[1])


class JobCollectionTests(TestCase):
    def test_enabled_sources_are_fetched_and_seen_jobs_are_skipped(self):
        profile = Profile.objects.create(name="Owner", enabled_sites=["Remotive"])
        listing = {
            "source": "Remotive",
            "external_id": "listing-1",
            "title": "Python Engineer",
            "company": "Example",
            "link": "https://example.com/job/1",
            "description": "Python work",
            "remote_scope": "Remote",
        }
        with patch("apps.jobs.collection.FETCHERS", {"Remotive": lambda: [listing]}):
            jobs, counts, _removed = collect_jobs(profile)
            self.assertEqual(len(jobs), 1)
            self.assertEqual(counts["Remotive: found"], 1)
            jobs, counts, _removed = collect_jobs(profile)
        self.assertEqual(jobs, [])
        self.assertEqual(counts["already seen"], 1)
