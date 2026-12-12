import json
from datetime import datetime, timezone as datetime_timezone
from html import unescape
import re
from urllib.request import Request, urlopen
from django.utils import timezone
from django.utils.dateparse import parse_datetime


def fetch_json(url):
    request = Request(url, headers={"User-Agent": "jobAuto/1.0"})
    with urlopen(request, timeout=20) as response:
        return json.loads(response.read().decode("utf-8"))


def _plain_text(value):
    if not value:
        return ""
    return unescape(re.sub(r"<[^>]*>", " ", str(value))).strip()


def _date(value):
    if not value:
        return None
    parsed = parse_datetime(str(value))
    if not parsed:
        try:
            parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        except ValueError:
            return None
    if timezone.is_naive(parsed):
        parsed = timezone.make_aware(parsed, timezone=datetime_timezone.utc)
    return parsed


def _normalise(source, item, *, title, company, location, link, description,
               external_id, posted_at=None, job_type="", seniority="", salary="",
               remote_scope=""):
    return {
        "source": source,
        "external_id": str(external_id or link),
        "title": str(title or "").strip(),
        "company": str(company or "Unknown company").strip(),
        "location": str(location or "").strip(),
        "remote_scope": str(remote_scope or location or "").strip(),
        "job_type": str(job_type or "").strip(),
        "seniority": str(seniority or "").strip(),
        "salary": str(salary or "").strip(),
        "description": _plain_text(description),
        "link": str(link or "").strip(),
        "posted_at": _date(posted_at),
    }


def _himalayas(item):
    return _normalise(
        "Himalayas", item,
        title=item.get("title"), company=item.get("companyName") or item.get("company"),
        location=item.get("location") or item.get("locationRestrictions"),
        link=item.get("applicationLink") or item.get("url"),
        description=item.get("description") or item.get("excerpt"),
        external_id=item.get("id"), posted_at=item.get("pubDate") or item.get("publishedAt"),
        job_type=item.get("employmentType"), seniority=item.get("seniority"),
        salary=item.get("salary"), remote_scope=item.get("location"),
    )


def _remotive(item):
    return _normalise(
        "Remotive", item,
        title=item.get("title"), company=item.get("company_name"),
        location=item.get("candidate_required_location"),
        link=item.get("url"), description=item.get("description"),
        external_id=item.get("id"), posted_at=item.get("publication_date"),
        job_type=item.get("job_type"), seniority=item.get("seniority"),
        salary=item.get("salary"), remote_scope=item.get("candidate_required_location"),
    )


def _remote_ok(item):
    return _normalise(
        "Remote OK", item,
        title=item.get("position"), company=item.get("company"),
        location=item.get("location"), link=item.get("url"),
        description=item.get("description"), external_id=item.get("id"),
        posted_at=item.get("date"), job_type=item.get("job_type"),
        seniority=item.get("seniority"), salary=item.get("salary"),
        remote_scope=item.get("location") or "Remote",
    )


def _arbeitnow(item):
    return _normalise(
        "Arbeitnow", item,
        title=item.get("title"), company=item.get("company_name"),
        location=item.get("location"), link=item.get("url"),
        description=item.get("description"), external_id=item.get("slug"),
        posted_at=item.get("created_at"), job_type=item.get("job_type"),
        seniority=item.get("seniority"), salary=item.get("salary"),
        remote_scope="Remote" if item.get("remote") else item.get("location"),
    )


def _jobicy(item):
    salary_min = item.get("salaryMin")
    salary_max = item.get("salaryMax")
    salary = item.get("salary") or ""
    if not salary and (salary_min or salary_max):
        currency = item.get("salaryCurrency") or "USD"
        period = item.get("salaryPeriod") or "year"
        salary = f"{currency} {salary_min or ''}-{salary_max or ''} / {period}"
    return _normalise(
        "Jobicy", item,
        title=item.get("jobTitle") or item.get("title"),
        company=item.get("companyName") or item.get("company"),
        location=item.get("jobGeo"), link=item.get("url"),
        description=item.get("jobDescription") or item.get("jobExcerpt"),
        external_id=item.get("id"), posted_at=item.get("pubDate"),
        job_type=", ".join(item.get("jobType", [])) if isinstance(item.get("jobType"), list) else item.get("jobType"),
        seniority=item.get("jobLevel"), salary=salary,
        remote_scope=item.get("jobGeo"),
    )


def _fetch_list(url, key=None, skip_first=False):
    data = fetch_json(url)
    items = data.get(key, []) if isinstance(data, dict) and key else data
    if not isinstance(items, list):
        return []
    if skip_first and items:
        items = items[1:]
    return items


def fetch_himalayas():
    return [_himalayas(job) for job in _fetch_list("https://himalayas.app/jobs/api", "jobs")]


def fetch_remotive():
    return [_remotive(job) for job in _fetch_list("https://remotive.com/api/remote-jobs", "jobs")]


def fetch_remote_ok():
    return [_remote_ok(job) for job in _fetch_list("https://remoteok.com/api", skip_first=True)]


def fetch_arbeitnow():
    return [_arbeitnow(job) for job in _fetch_list("https://www.arbeitnow.com/api/job-board-api", "data")]


def fetch_jobicy():
    return [_jobicy(job) for job in _fetch_list("https://jobicy.com/api/v2/remote-jobs", "jobs")]


FETCHERS = {
    "Himalayas": fetch_himalayas,
    "Remotive": fetch_remotive,
    "Remote OK": fetch_remote_ok,
    "Arbeitnow": fetch_arbeitnow,
    "Jobicy": fetch_jobicy,
}
