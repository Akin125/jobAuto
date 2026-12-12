from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from apps.candidates.models import Profile
from apps.jobs.models import Job
from apps.applications.models import Application


class Command(BaseCommand):
    help = "Load sample owner profile and application data"

    def handle(self, *args, **options):
        user = get_user_model().objects.filter(username="demo").first()
        if not user:
            user = get_user_model().objects.create_superuser(
                "demo", "demo@example.com", "demo-password"
            )

        profile, _ = Profile.objects.get_or_create(
            name="Akin",
            defaults={
                "email": "demo@example.com",
                "location": "Nigeria",
                "summary": "Full-stack engineer focused on Python, Django and React.",
                "experience": [{"title": "Software Engineer", "company": "Example Company", "years": "2022-2026"}],
                "skills": ["Python", "Django", "React", "PostgreSQL"],
                "projects": [{"name": "Job application agent", "description": "Full-stack Django and Next.js application"}],
                "education": [{"school": "Example University", "qualification": "BSc"}],
                "job_titles": ["Full-Stack Engineer", "Django Developer"],
                "must_have_keywords": ["Python", "React"],
                "allowed_locations": ["Worldwide", "Africa", "EMEA", "Nigeria"],
                "job_types": ["Full-time", "Contract"],
                "seniority": ["Mid", "Senior"],
                "enabled_sites": ["Himalayas", "Remotive", "Remote OK"],
            },
        )

        if Job.objects.count() == 0:
            job = Job.objects.create(
                source="Himalayas",
                external_id="sample-1",
                title="Remote Django and React Engineer",
                company="Example Company",
                location="Worldwide",
                remote_scope="remote",
                job_type="Full-time",
                seniority="Senior",
                description="Build and maintain Python, Django and React applications.",
                link="https://example.com/jobs/sample-1",
            )
            Application.objects.create(
                job=job,
                match_score=92,
                strengths=["Python", "Django", "React"],
                gaps=["No listed cloud experience"],
                cv_text="Akin\nSoftware Engineer\nPython | Django | React",
                cover_letter="I am an experienced full-stack engineer with hands-on experience building Django and React applications.",
            )

        self.stdout.write(self.style.SUCCESS("Sample data loaded (demo / demo-password)"))
