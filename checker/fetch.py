import requests

HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; ContentCheckerBot/1.0)"}


def fetch_page(url: str, timeout: int = 10) -> dict:
    """Download a page and return its status, HTML, and load time."""
    try:
        resp = requests.get(url, headers=HEADERS, timeout=timeout, allow_redirects=True)
        content_type = resp.headers.get("Content-Type", "")
        is_html = "text/html" in content_type
        return {
            "url": resp.url,
            "status": resp.status_code,
            "html": resp.text if is_html else "",
            "is_html": is_html,
            "load_time": resp.elapsed.total_seconds(),
            "error": None,
        }
    except requests.RequestException as e:
        return {
            "url": url,
            "status": None,
            "html": "",
            "is_html": False,
            "load_time": None,
            "error": str(e),
        }