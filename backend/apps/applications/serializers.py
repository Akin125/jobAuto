from rest_framework import serializers
from apps.candidates.models import Profile
from .models import Application


class ApplicationSerializer(serializers.ModelSerializer):
    job_title = serializers.CharField(source="job.title", read_only=True)
    company = serializers.CharField(source="job.company", read_only=True)
    job_link = serializers.CharField(source="job.link", read_only=True)
    job_description = serializers.CharField(source="job.description", read_only=True)
    job_location = serializers.CharField(source="job.location", read_only=True)
    job_source = serializers.CharField(source="job.source", read_only=True)

    class Meta:
        model = Application
        fields = (
            "id", "job", "job_title", "company", "job_link", "job_description",
            "job_location", "job_source", "status", "match_score",
            "strengths", "gaps", "nigeria_applicable", "cv_text", "cover_letter",
            "notes", "fact_check_ok", "fact_check_problems", "created_at", "updated_at",
        )
        read_only_fields = (
            "id", "job", "status", "match_score", "strengths", "gaps",
            "nigeria_applicable", "fact_check_ok", "fact_check_problems",
            "created_at", "updated_at",
        )


class ProfileSerializer(serializers.ModelSerializer):
    AVAILABLE_SITES = {"Himalayas", "Remotive", "Remote OK", "Arbeitnow", "Jobicy"}

    class Meta:
        model = Profile
        fields = "__all__"
        read_only_fields = ("id", "updated_at")

    def validate_minimum_score(self, value):
        if value > 100:
            raise serializers.ValidationError("Minimum score must be between 0 and 100.")
        return value

    def validate_minimum_salary(self, value):
        if value < 0:
            raise serializers.ValidationError("Minimum salary cannot be negative.")
        return value

    def validate_daily_target(self, value):
        if value > 20:
            raise serializers.ValidationError("Daily target cannot exceed 20 applications.")
        return value

    def validate(self, attrs):
        for field in (
            "job_titles", "must_have_keywords", "avoid_words", "allowed_locations",
            "job_types", "seniority", "companies_to_avoid", "enabled_sites",
            "skills", "experience", "projects", "education",
        ):
            value = attrs.get(field)
            if value is not None and not isinstance(value, list):
                raise serializers.ValidationError({field: "Expected a list."})
        work_type = attrs.get("work_type", getattr(self.instance, "work_type", "remote"))
        if work_type not in {"remote", "remote_hybrid"}:
            raise serializers.ValidationError({"work_type": "Choose remote or remote_hybrid."})
        sites = attrs.get("enabled_sites", getattr(self.instance, "enabled_sites", []))
        unknown_sites = set(sites) - self.AVAILABLE_SITES
        if unknown_sites:
            raise serializers.ValidationError({
                "enabled_sites": f"Unsupported job sites: {', '.join(sorted(unknown_sites))}."
            })
        return attrs
