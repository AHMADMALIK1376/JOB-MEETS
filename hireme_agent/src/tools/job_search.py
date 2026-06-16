import requests

from src.config import settings

_BASE = "https://api.adzuna.com/v1/api/jobs"


def search_jobs(query, location, count):
    """Search the Adzuna jobs API and return a clean list of job dicts.

    Returns an empty list (and prints a warning) if the request fails or no
    results come back.
    """
    country = settings.ADZUNA_COUNTRY
    url = f"{_BASE}/{country}/search/1"
    params = {
        "app_id": settings.ADZUNA_APP_ID,
        "app_key": settings.ADZUNA_APP_KEY,
        "results_per_page": count,
        "what": query,
        "content-type": "application/json",
    }
    if location:
        params["where"] = location

    try:
        resp = requests.get(url, params=params, timeout=15)
        resp.raise_for_status()
        payload = resp.json()
    except Exception as e:  # noqa: BLE001 - any failure means "no jobs"
        print(f"[job_search] WARNING: Adzuna request failed: {e}")
        return []

    results = payload.get("results", [])
    if not results:
        print("[job_search] WARNING: Adzuna returned no results")
        return []

    jobs = []
    for r in results:
        jobs.append(
            {
                "id": str(r.get("id", "")),
                "title": (r.get("title") or "").strip(),
                "company": (r.get("company") or {}).get("display_name", "Unknown"),
                "location": (r.get("location") or {}).get("display_name", "Unknown"),
                "salary": _format_salary(r),
                "description": (r.get("description") or "")[:600],
                "url": r.get("redirect_url", ""),
            }
        )

    print(f"[job_search] Found {len(jobs)} jobs for query '{query}'")
    return jobs


def _format_salary(r):
    lo = r.get("salary_min")
    hi = r.get("salary_max")
    if lo and hi:
        return f"{int(lo):,} - {int(hi):,}"
    if lo:
        return f"From {int(lo):,}"
    if hi:
        return f"Up to {int(hi):,}"
    return "Not specified"
