from django.db import models
from django.db import transaction
from django.core.exceptions import ValidationError
from apps.jobs.models import Job


class Application(models.Model):
    PENDING_REVIEW = "pending_review"
    APPROVED = "approved"
    REJECTED = "rejected"
    APPLIED = "applied"
    INTERVIEW = "interview"
    OFFER = "offer"
    CLOSED = "closed"

    STATUS_CHOICES = [
        (PENDING_REVIEW, "Pending review"),
        (APPROVED, "Approved"),
        (REJECTED, "Rejected"),
        (APPLIED, "Applied"),
        (INTERVIEW, "Interview"),
        (OFFER, "Offer"),
        (CLOSED, "Closed"),
    ]

    ALLOWED_TRANSITIONS = {
        PENDING_REVIEW: {APPROVED, REJECTED},
        APPROVED: {APPLIED, REJECTED},
        REJECTED: set(),
        APPLIED: {INTERVIEW, CLOSED},
        INTERVIEW: {OFFER, CLOSED},
        OFFER: {CLOSED},
        CLOSED: set(),
    }

    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name="applications")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=PENDING_REVIEW)
    match_score = models.PositiveIntegerField(default=0)
    strengths = models.JSONField(default=list, blank=True)
    gaps = models.JSONField(default=list, blank=True)
    nigeria_applicable = models.BooleanField(default=True)
    cv_text = models.TextField(blank=True)
    cover_letter = models.TextField(blank=True)
    notes = models.TextField(blank=True)
    fact_check_ok = models.BooleanField(default=True)
    fact_check_problems = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    @transaction.atomic
    def change_status(self, new_status):
        if new_status not in self.ALLOWED_TRANSITIONS.get(self.status, set()):
            raise ValidationError(f"Cannot change status from {self.status} to {new_status}")
        old_status = self.status
        self.status = new_status
        self.save(update_fields=["status", "updated_at"])
        StatusHistory.objects.create(application=self, from_status=old_status, to_status=new_status)

    def __str__(self):
        return f"{self.job.title} ({self.status})"


class StatusHistory(models.Model):
    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name="status_history")
    from_status = models.CharField(max_length=20)
    to_status = models.CharField(max_length=20)
    changed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-changed_at",)
