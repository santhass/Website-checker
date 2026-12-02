import requests
from .fetch import HEADERS


def check_link(url: str, timeout: int = 8) -> int | None:
    """Return the HTTP status code for a link, or None if unreachable."""
    try:
        r = requests.head(url, headers=HEADERS, timeout=timeout, allow_redirects=True)
        # Some servers reject HEAD requests; retry with GET
        if r.status_code in (403, 405, 501):
            r = requests.get(url, headers=HEADERS, timeout=timeout, stream=True, allow_redirects=True)
            r.close()
        return r.status_code
    except requests.RequestException:
        return None


def is_broken(status: int | None) -> bool:
    return status is None or status >= 400


def image_size_bytes(url: str, timeout: int = 8) -> int | None:
    """Return the image size from the Content-Length header, if the server provides it."""
    try:
        r = requests.head(url, headers=HEADERS, timeout=timeout, allow_redirects=True)
        length = r.headers.get("Content-Length")
        return int(length) if length else None
    except (requests.RequestException, ValueError):
        return None