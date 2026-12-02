from checker.fetch import fetch_page
from checker.parser import parse_page

page = fetch_page("https://example.com")
print("Status:", page["status"], "| Load time:", page["load_time"], "| Error:", page["error"])

parsed = parse_page(page["html"], page["url"])
print("Title:", parsed["title"])
print("Description missing:", parsed["description_missing"])
print("Internal links:", parsed["internal_links"])
print("External links:", parsed["external_links"])
print("Images:", parsed["images"])