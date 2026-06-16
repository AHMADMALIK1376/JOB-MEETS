import re

import requests

_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    )
}

_SCRIPT_STYLE_RE = re.compile(r"<(script|style)[^>]*>.*?</\1>", re.S | re.I)
_TAG_RE = re.compile(r"<[^>]+>")
_WS_RE = re.compile(r"\s+")


def fetch_job_details(url):
    """Fetch a job listing page and return the first 1500 chars of clean text.

    Uses a realistic browser User-Agent and a 10s timeout. On any failure it
    returns a friendly fallback string rather than raising.
    """
    print(f"[job_scraper] Scraping: {url}")
    try:
        resp = requests.get(url, headers=_HEADERS, timeout=10)
        resp.raise_for_status()
        html = resp.text
    except Exception as e:  # noqa: BLE001 - any failure -> fallback text
        print(f"[job_scraper] WARNING: failed to fetch {url}: {e}")
        return "The full details for this listing could not be fetched."

    text = _SCRIPT_STYLE_RE.sub(" ", html)
    text = _TAG_RE.sub(" ", text)
    text = _WS_RE.sub(" ", text).strip()
    return text[:1500]
