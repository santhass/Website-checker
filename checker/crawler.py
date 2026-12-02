from collections import deque
from .fetch import fetch_page
from .parser import parse_page

# Skip links to files that are not web pages
SKIP_EXTENSIONS = (".pdf", ".jpg", ".jpeg", ".png", ".gif", ".zip", ".mp4", ".webp", ".svg")


def crawl(start_url: str, max_pages: int = 5) -> dict:
    """Visit internal pages breadth-first, up to max_pages."""
    queue = deque([start_url])
    visited = set()
    results = {}

    while queue and len(results) < max_pages:
        url = queue.popleft()
        if url in visited:
            continue
        visited.add(url)

        page = fetch_page(url)

        if page["error"] or not page["is_html"] or page["status"] != 200:
            results[url] = {"fetch": page, "parsed": None}
            continue

        parsed = parse_page(page["html"], page["url"])
        results[url] = {"fetch": page, "parsed": parsed}

        for link in parsed["internal_links"]:
            if link not in visited and not link.lower().endswith(SKIP_EXTENSIONS):
                queue.append(link)

    return results