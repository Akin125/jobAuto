from django.core.management.base import BaseCommand, CommandError
from apps.candidates.models import Profile
from apps.jobs.collection import collect_jobs


class Command(BaseCommand):
    help = "Fetch enabled public sources, deduplicate listings, and report filter removals."

    def handle(self, *args, **options):
        profile = Profile.objects.first()
        if not profile:
            raise CommandError("Create a candidate profile before fetching jobs.")
        jobs, counts, removed = collect_jobs(profile)
        self.stdout.write(f"Eligible new jobs: {len(jobs)}")
        for label, count in sorted(counts.items()):
            self.stdout.write(f"{label}: {count}")
        for label, count in sorted(removed.items()):
            self.stdout.write(f"Removed by {label}: {count}")
