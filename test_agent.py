from checker.crawler import crawl
from checker.issues import find_issues
from checker.agent import write_fixes

results = crawl("https://example.com", max_pages=3)
issues = find_issues(results)

print(f"\nIssues found: {len(issues)}")
for i in issues:
    print(f"  [{i['severity']}] {i['page']} | {i['type']} | {i['detail']}")

output = write_fixes(issues)
print("\nSummary:", output["summary"])
print("\nTop fixes:")
for f in output["fixes"][:5]:
    print(f"  {f['priority']}. [{f['severity']}] {f['page']}: {f['fix']}")