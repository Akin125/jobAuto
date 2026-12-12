from django.db import models


class Job(models.Model):
    source = models.CharField(max_length=100)
    external_id = models.CharField(max_length=255, blank=True)
    title = models.CharField(max_length=300)
    company = models.CharField(max_length=300)
    location = models.CharField(max_length=300, blank=True)
    remote_scope = models.CharField(max_length=100, blank=True)
    job_type = models.CharField(max_length=100, blank=True)
    seniority = models.CharField(max_length=100, blank=True)
    salary = models.CharField(max_length=200, blank=True)
    description = models.TextField(blank=True)
    link = models.URLField(max_length=1000)
    posted_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("source", "external_id")
        ordering = ("-posted_at", "-created_at")

    def __str__(self):
        return f"{self.title} at {self.company}"
