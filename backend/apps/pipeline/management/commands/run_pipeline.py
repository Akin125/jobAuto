import logging
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone
from apps.applications.models import Application
from apps.candidates.models import Profile
from apps.jobs.collection import collect_jobs
from apps.pipeline.processing import process_job

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = "Run the local fetch, filter, score, document, and review-queue workflow."

    def add_arguments(self, parser):
        parser.add_argument("--dry-run", action="store_true")

    def handle(self, *args, **options):
        profile = Profile.objects.first()
        if not profile:
            raise CommandError("Create a candidate profile before running the pipeline.")
        jobs, counts, removed = collect_jobs(profile)
        for label, count in sorted(counts.items()):
            self.stdout.write(f"{label}: {count}")
        for label, count in sorted(removed.items()):
            self.stdout.write(f"Removed by {label}: {count}")

        if options["dry_run"]:
            self.stdout.write(f"Dry run: {len(jobs)} new matching jobs; no AI calls made.")
            return

        today = timezone.localdate()
        processed_today = Application.objects.filter(created_at__date=today).count()
        remaining = max(0, profile.daily_target - processed_today)
        jobs = jobs[:remaining]
        results = {"created": 0, "skipped": 0, "errors": 0}
        for job in jobs:
            try:
                result = process_job(job, profile)
            except Exception:
                logger.exception("Could not process job %s", job.pk)
                results["errors"] += 1
                continue
            if result["status"] == "created":
                results["created"] += 1
            else:
                results["skipped"] += 1
                self.stdout.write(f"Skipped {job.title}: {result['status']}")
        self.stdout.write(
            "Pipeline complete: "
            f"{results['created']} applications created, "
            f"{results['skipped']} skipped, {results['errors']} errors."
        )
