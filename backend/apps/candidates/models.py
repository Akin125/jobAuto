from django.db import models


class Profile(models.Model):
    name = models.CharField(max_length=200)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=50, blank=True)
    location = models.CharField(max_length=200, blank=True)
    summary = models.TextField(blank=True)
    experience = models.JSONField(default=list, blank=True)
    skills = models.JSONField(default=list, blank=True)
    projects = models.JSONField(default=list, blank=True)
    education = models.JSONField(default=list, blank=True)
    job_titles = models.JSONField(default=list, blank=True)
    must_have_keywords = models.JSONField(default=list, blank=True)
    avoid_words = models.JSONField(default=list, blank=True)
    work_type = models.CharField(max_length=50, default="remote")
    allowed_locations = models.JSONField(default=list, blank=True)
    job_types = models.JSONField(default=list, blank=True)
    seniority = models.JSONField(default=list, blank=True)
    minimum_salary = models.IntegerField(default=0)
    posted_within_days = models.PositiveIntegerField(default=14)
    companies_to_avoid = models.JSONField(default=list, blank=True)
    enabled_sites = models.JSONField(default=list, blank=True)
    minimum_score = models.PositiveIntegerField(default=70)
    daily_target = models.PositiveIntegerField(default=20)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name
