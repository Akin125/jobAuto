from celery import shared_task


@shared_task(name="core.ping")
def ping(message: str = "pong") -> dict[str, str]:
    """Simple health-check task to verify Celery worker connectivity."""
    return {"status": "ok", "message": message}

