import logging
from apps.ai.client import AIClient
from apps.applications.models import Application
from apps.jobs.filters import passes_profile_filters, skill_overlap
from apps.jobs.models import Job
from .fact_check import (
    fact_check_cv, profile_fact_strings, render_cv, validate_cv_facts,
)

logger = logging.getLogger(__name__)


def profile_payload(profile):
    return {
        "name": profile.name,
        "email": profile.email,
        "phone": profile.phone,
        "location": profile.location,
        "summary": profile.summary,
        "experience": profile.experience,
        "skills": profile.skills,
        "projects": profile.projects,
        "education": profile.education,
    }


def job_payload(job):
    return {
        "title": job.title,
        "company": job.company,
        "location": job.location,
        "description": job.description,
        "job_type": job.job_type,
        "seniority": job.seniority,
        "salary": job.salary,
        "link": job.link,
        "source": job.source,
    }


def _fallback_facts(profile):
    source_values = profile_fact_strings(profile)
    return {
        "summary": profile.summary if profile.summary in source_values else "",
        "skills": [str(item) for item in profile.skills if isinstance(item, str)],
        "experience": [
            value for item in profile.experience
            for value in profile_fact_strings_from_item(item)
        ],
        "projects": [
            value for item in profile.projects
            for value in profile_fact_strings_from_item(item)
        ],
        "education": [
            value for item in profile.education
            for value in profile_fact_strings_from_item(item)
        ],
    }


def profile_fact_strings_from_item(item):
    if isinstance(item, str):
        return [item] if item.strip() else []
    if isinstance(item, dict):
        return [
            value
            for nested in item.values()
            for value in profile_fact_strings_from_item(nested)
        ]
    if isinstance(item, (list, tuple)):
        return [
            value
            for nested in item
            for value in profile_fact_strings_from_item(nested)
        ]
    return []


def process_job(job, profile, ai_client=None):
    if Application.objects.filter(job=job).exists():
        return {"status": "already_processed", "job_id": job.pk}

    client = ai_client or AIClient()
    profile_data = profile_payload(profile)
    job_data = job_payload(job)
    score = client.score_job(profile_data, job_data)
    if score["score"] < profile.minimum_score:
        return {"status": "below_minimum_score", "job_id": job.pk, "score": score["score"]}
    if not score["nigeria_applicable"]:
        return {"status": "not_open_to_nigeria", "job_id": job.pk, "score": score["score"]}

    problems = []
    facts = None
    for attempt in range(2):
        try:
            candidate = client.generate_cv_facts(
                profile_data, job_data, score, retry=bool(attempt)
            )
            problems = validate_cv_facts(candidate, profile)
            if not problems:
                facts = candidate
                break
        except (RuntimeError, ValueError) as exc:
            problems = [f"CV generation failed: {exc}"]
        if attempt == 0:
            logger.warning("Retrying CV generation for job %s: %s", job.pk, problems)

    if facts is None:
        facts = _fallback_facts(profile)
        problems.append("AI CV facts were unverified; CV was rebuilt from saved profile facts.")

    cv_text = render_cv(facts, profile)
    problems.extend(fact_check_cv(cv_text, profile))
    letter = ""
    letter_problem = None
    for attempt in range(2):
        try:
            letter = client.generate_cover_letter(profile_data, job_data, score)
            word_count = len(letter.split())
            if 250 <= word_count <= 350:
                letter_problem = None
                break
            letter_problem = f"Cover letter is {word_count} words; expected 250-350."
            letter = ""
        except (RuntimeError, ValueError) as exc:
            letter_problem = f"Cover letter generation failed: {exc}"
            letter = ""
        if attempt == 0:
            logger.warning("Retrying cover letter generation for job %s", job.pk)
    if letter_problem:
        problems.append(letter_problem)

    application = Application.objects.create(
        job=job,
        match_score=score["score"],
        strengths=score["strengths"],
        gaps=score["gaps"],
        nigeria_applicable=score["nigeria_applicable"],
        cv_text=cv_text,
        cover_letter=letter,
        fact_check_ok=not problems,
        fact_check_problems=problems,
    )
    return {"status": "created", "application_id": application.pk, "score": score["score"]}
