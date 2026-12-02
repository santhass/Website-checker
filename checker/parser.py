from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup


def parse_page(html: str, base_url: str) -> dict:
    """Extract SEO fields, links, and images from a page's HTML."""
    soup = BeautifulSoup(html, "html.parser")

    # Title
    title = soup.title.string.strip() if soup.title and soup.title.string else ""

    # Meta description
    meta = soup.find("meta", attrs={"name": "description"})
    description = meta.get("content", "").strip() if meta else ""

    # Links
    base_domain = urlparse(base_url).netloc
    internal, external = [], []
    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        if href.startswith(("mailto:", "tel:", "javascript:", "#")):
            continue
        absolute = urljoin(base_url, href).split("#")[0]
        parsed = urlparse(absolute)
        if parsed.scheme not in ("http", "https"):
            continue
        if parsed.netloc == base_domain:
            internal.append(absolute)
        else:
            external.append(absolute)

    # Images
    images = []
    for img in soup.find_all("img"):
        src = img.get("src")
        alt = img.get("alt")
        images.append({
            "src": urljoin(base_url, src) if src else None,
            "alt_missing": alt is None or not alt.strip(),
        })

    return {
        "title": title,
        "title_missing": not title,
        "description": description,
        "description_missing": not description,
        "internal_links": list(dict.fromkeys(internal)),
        "external_links": list(dict.fromkeys(external)),
        "images": images,
    }