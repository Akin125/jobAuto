import hashlib
import logging
from collections import Counter
from django.db import IntegrityError, transaction
from apps.jobs.filters import passes_profile_filters, skill_overlap
from .models import Job
from .sources import FETCHERS

logger = logging.getLogger(__name__)


def collect_jobs(profile, limit=30):
    counts = Counter()
    removed = Counter()
    candidates = []
    for site in profile.enabled_sites:
        fetcher = FETCHERS.get(site)
        if fetcher is None:
            logger.warning("Ignoring unsupported configured job site: %s", site)
            continue
        try:
            records = fetcher()
        except Exception:
            logger.exception("Job source %s failed; continuing with remaining sources", site)
            counts[f"{site}: errors"] += 1
            continue
        counts[f"{site}: found"] += len(records)

        for record in records:
            title = str(record.get("title") or "").strip()
            company = str(record.get("company") or "").strip()
            link = str(record.get("link") or "").strip()
            if not title or not company or not link:
                counts[f"{site}: invalid"] += 1
                continue
            source = str(record.get("source") or site)
            external_id = str(record.get("external_id") or "").strip()
            if not external_id or len(external_id) > 255:
                external_id = hashlib.sha256(
                    f"{source}|{link}|{title}|{company}".encode("utf-8")
                ).hexdigest()

            if Job.objects.filter(source=source, external_id=external_id).exists():
                counts["already seen"] += 1
                continue
            try:
                with transaction.atomic():
                    job = Job.objects.create(
                        source=source,
                        external_id=external_id,
                        title=title[:300],
                        company=company[:300],
                        location=str(record.get("location") or "")[:300],
                        remote_scope=str(record.get("remote_scope") or "")[:100],
                        job_type=str(record.get("job_type") or "")[:100],
                        seniority=str(record.get("seniority") or "")[:100],
                        salary=str(record.get("salary") or "")[:200],
                        description=str(record.get("description") or ""),
                        link=link,
                        posted_at=record.get("posted_at"),
                    )
            except IntegrityError:
                counts["already seen"] += 1
                continue

            matches, reasons = passes_profile_filters(job, profile)
            if not matches:
                removed.update(reasons)
                continue
            candidates.append(job)

    candidates.sort(key=lambda job: (skill_overlap(job, profile), job.posted_at is not None, job.posted_at), reverse=True)
    return candidates[:limit], counts, removed
