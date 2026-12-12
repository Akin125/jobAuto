from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from apps.applications.models import Application


class Command(BaseCommand):
    help = "Print a local preview of applications created in the last 24 hours."

    def handle(self, *args, **options):
        cutoff = timezone.now() - timedelta(hours=24)
        applications = Application.objects.select_related("job").filter(
            created_at__gte=cutoff
        ).order_by("-match_score")
        if not applications.exists():
            self.stdout.write("No new applications in the last 24 hours; no digest to send.")
            return
        self.stdout.write(f"New job matches from the last 24 hours ({applications.count()}):")
        for application in applications:
            self.stdout.write(
                f"- {application.job.title} at {application.job.company} "
                f"(score {application.match_score}, status {application.get_status_display()}) "
                f"{application.job.link}"
            )
