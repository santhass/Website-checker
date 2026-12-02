from .checks import check_link, is_broken, image_size_bytes

SEVERITY = {
    "broken_page": "High",
    "broken_internal_link": "High",
    "broken_external_link": "High",
    "missing_title": "Medium",
    "missing_description": "Medium",
    "slow_page": "Medium",
    "missing_alt": "Low",
    "large_image": "Low",
}

DEFAULT_FIX = {
    "broken_page": "Fix the page or redirect it so it returns a working response.",
    "broken_internal_link": "Update or remove this link so it points to a working page.",
    "broken_external_link": "Replace or remove this external link.",
    "missing_title": "Add a unique, descriptive title tag to the page.",
    "missing_description": "Add a meta description of 120 to 160 characters summarizing the page.",
    "slow_page": "Reduce page weight, optimize images, and enable caching.",
    "missing_alt": "Add descriptive alt text to images, or empty alt text for decorative images.",
    "large_image": "Compress or resize the image, or serve it in a modern format such as WebP.",
}

LARGE_IMAGE_BYTES = 500 * 1024
SLOW_PAGE_SECONDS = 3.0
MAX_IMAGE_CHECKS_PER_PAGE = 10
MAX_INTERNAL_LINK_CHECKS = 50
MAX_EXTERNAL_LINK_CHECKS = 20


def make_issue(page: str, kind: str, detail: str) -> dict:
    return {
        "page": page,
        "type": kind,
        "severity": SEVERITY[kind],
        "detail": detail,
        "default_fix": DEFAULT_FIX[kind],
    }


def find_issues(results: dict) -> list[dict]:
    """Turn crawl results into a flat list of issues."""
    issues = []
    internal_sources = {}   # link -> first page that links to it
    external_sources = {}

    for page_url, data in results.items():
        fetch = data["fetch"]
        parsed = data["parsed"]

        # Broken page
        if fetch["error"] or (fetch["status"] and fetch["status"] >= 400):
            detail = f"Status {fetch['status']}" if fetch["status"] else f"No response: {fetch['error']}"
            issues.append(make_issue(page_url, "broken_page", detail))
            continue

        if parsed is None:
            continue   # non-HTML page or redirect; nothing else to check

        if parsed["title_missing"]:
            issues.append(make_issue(page_url, "missing_title", "The page has no title tag"))

        if parsed["description_missing"]:
            issues.append(make_issue(page_url, "missing_description", "No meta description found"))

        missing_alt = sum(img["alt_missing"] for img in parsed["images"])
        if missing_alt:
            issues.append(make_issue(page_url, "missing_alt", f"{missing_alt} image(s) without alt text"))

        load_time = fetch["load_time"] or 0
        if load_time > SLOW_PAGE_SECONDS:
            issues.append(make_issue(page_url, "slow_page", f"Loaded in {load_time:.1f} seconds"))

        for img in parsed["images"][:MAX_IMAGE_CHECKS_PER_PAGE]:
            if img["src"]:
                size = image_size_bytes(img["src"])
                if size and size > LARGE_IMAGE_BYTES:
                    issues.append(make_issue(page_url, "large_image",
                                             f"{img['src']} is {size // 1024} KB"))

        for link in parsed["internal_links"]:
            internal_sources.setdefault(link, page_url)
        for link in parsed["external_links"]:
            external_sources.setdefault(link, page_url)

    # Internal links: skip pages already checked during the crawl
    checked_internal = 0
    for link, source in internal_sources.items():
        if link in results:
            continue
        if checked_internal >= MAX_INTERNAL_LINK_CHECKS:
            break
        checked_internal += 1
        status = check_link(link)
        if is_broken(status):
            issues.append(make_issue(source, "broken_internal_link",
                                     f"Link to {link} returned {status or 'no response'}"))

    # External links: sample only
    for link, source in list(external_sources.items())[:MAX_EXTERNAL_LINK_CHECKS]:
        status = check_link(link)
        if is_broken(status):
            issues.append(make_issue(source, "broken_external_link",
                                     f"Link to {link} returned {status or 'no response'}"))

    return issues