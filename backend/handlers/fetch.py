from apps.jobs.sources import fetch_himalayas, fetch_remotive, fetch_remote_ok, fetch_arbeitnow, fetch_jobicy

FETCHERS = {
    "Himalayas": fetch_himalayas,
    "Remotive": fetch_remotive,
    "Remote OK": fetch_remote_ok,
    "Arbeitnow": fetch_arbeitnow,
    "Jobicy": fetch_jobicy,
}
