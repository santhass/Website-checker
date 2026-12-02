from checker.crawler import crawl
from checker.checks import check_link, is_broken

START_URL = "https://example.com"   # change to a site you own or may test
MAX_PAGES = 5

if __name__ == "__main__":
    results = crawl(START_URL, max_pages=MAX_PAGES)

    print(f"\nPages crawled: {len(results)}\n")
    for url, data in results.items():
        fetch = data["fetch"]
        parsed = data["parsed"]
        print(f"URL: {url}")
        print(f"  Status: {fetch['status']}  Load time: {fetch['load_time']}s")
        if parsed:
            print(f"  Title: {parsed['title'] or '(missing)'}")
            print(f"  Meta description missing: {parsed['description_missing']}")
            print(f"  Images: {len(parsed['images'])}, missing alt: "
                  f"{sum(img['alt_missing'] for img in parsed['images'])}")
            print(f"  Internal links: {len(parsed['internal_links'])}, "
                  f"external: {len(parsed['external_links'])}")
            for link in parsed["external_links"][:3]:
                status = check_link(link)
                flag = "BROKEN" if is_broken(status) else "ok"
                print(f"    external {status} [{flag}] {link}")
        print()