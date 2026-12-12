from datetime import timedelta
import re
from django.utils import timezone


def contains_any(text, values):
    normalized = re.sub(r"[^a-z0-9]+", "", (text or "").casefold())
    return any(
        re.sub(r"[^a-z0-9]+", "", str(value).casefold()) in normalized
        for value in values
        if str(value).strip()
    )


def _remote_kind(job):
    signal = f"{job.remote_scope} {job.location}".casefold()
    if "hybrid" in signal:
        return "hybrid"
    if any(word in signal for word in ("remote", "worldwide", "anywhere", "distributed")):
        return "remote"
    if job.source.casefold() in {"himalayas", "remotive", "remote ok", "arbeitnow", "jobicy"}:
        return "remote"
    return "onsite"


def _seniority(job):
    if job.seniority:
        return job.seniority
    title = job.title.casefold()
    for level, words in (
        ("intern", ("intern", "graduate", "entry-level", "junior")),
        ("mid", ("mid-level", "mid level", "intermediate")),
        ("senior", ("senior", "staff", "principal", "lead")),
        ("director", ("director", "vp", "vice president", "head of")),
    ):
        if any(word in title for word in words):
            return level
    return "unspecified"


def _salary_monthly_floor(salary):
    if not salary:
        return None
    text = salary.casefold().replace(",", "")
    if not ("$" in text or re.search(r"\busd\b", text)):
        return None
    numbers = re.findall(r"\d+(?:\.\d+)?", text)
    if not numbers:
        return None
    amount = float(numbers[0])
    if "k" in text:
        amount *= 1000
    if any(period in text for period in ("/year", "per year", "annual", "yearly", "annually")):
        amount /= 12
    elif any(period in text for period in ("/hour", "per hour", "hourly")):
        amount *= 160
    elif any(period in text for period in ("/week", "per week", "weekly")):
        amount *= 52 / 12
    elif any(period in text for period in ("/month", "per month", "monthly")):
        pass
    else:
        return None
    if amount > 1_000_000:
        return None
    return amount


def _location_allowed(job, profile):
    allowed = [str(value).strip() for value in profile.allowed_locations if str(value).strip()]
    if not allowed or contains_any(" ".join(allowed), ["worldwide", "anywhere"]):
        return True
    location = f"{job.location} {job.remote_scope}".casefold()
    if any(value in location for value in ("worldwide", "anywhere", "global")):
        return True
    return any(value.casefold() in location for value in allowed)


def passes_profile_filters(job, profile):
    removed = []
    title_description = f"{job.title}\n{job.description}"

    if profile.job_titles and not contains_any(job.title, profile.job_titles):
        removed.append("job title")
    if profile.must_have_keywords and not contains_any(job.description, profile.must_have_keywords):
        removed.append("must-have keyword")
    if profile.avoid_words and contains_any(title_description, profile.avoid_words):
        removed.append("avoid word")

    remote_kind = _remote_kind(job)
    if profile.work_type == "remote" and remote_kind != "remote":
        removed.append("work type")
    elif profile.work_type in {"remote_hybrid", "remote+hybrid"} and remote_kind == "onsite":
        removed.append("work type")

    if not _location_allowed(job, profile):
        removed.append("allowed location")

    if profile.companies_to_avoid and contains_any(job.company, profile.companies_to_avoid):
        removed.append("company")
    if profile.job_types and not contains_any(job.job_type, profile.job_types):
        removed.append("job type")
    if profile.seniority and not contains_any(_seniority(job), profile.seniority):
        removed.append("seniority")
    if profile.posted_within_days and job.posted_at:
        cutoff = timezone.now() - timedelta(days=profile.posted_within_days)
        if job.posted_at < cutoff:
            removed.append("posted date")

    salary = _salary_monthly_floor(job.salary)
    if profile.minimum_salary and salary is not None and salary < profile.minimum_salary:
        removed.append("minimum salary")

    return not removed, removed


def skill_overlap(job, profile):
    description = f"{job.title} {job.description}".casefold()
    return sum(1 for skill in profile.skills if str(skill).casefold() in description)
