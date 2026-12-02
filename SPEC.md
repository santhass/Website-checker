# Website Content Checker Agent: Specification

## Goal
Given a website URL, crawl up to 10 pages of that site, run automated checks,
and produce a prioritized fix list and a downloadable report.

## Users
A website owner or content editor who wants a health check before publishing.

## Input
- Start URL (for example, https://example.com)
- Page limit (1 to 10, default 5)

## Checks in scope
1. Broken pages (status 400+ or no response)
2. Broken internal links (up to 50 checked)
3. Broken external links (up to 20 checked)
4. Missing page title
5. Missing meta description
6. Images without alt text
7. Large images (over 500 KB, from the Content-Length header)
8. Slow pages (load time over 3 seconds)

## Output
- Score out of 100
- Issues table: page, type, severity, detail
- Ranked fix list with plain-English fixes, written by the AI agent
- Downloadable Markdown report

## Out of scope
- Automatically fixing the website
- Pages behind a login
- JavaScript-rendered content (single-page apps)
- Accessibility audits beyond alt text
- Databases, background jobs, or user accounts

## Severity and scoring
- High: broken pages and broken links (-10 points each)
- Medium: missing title, missing description, slow pages (-5 each)
- Low: missing alt text, large images (-2 each)
- Start at 100, minimum 0

## Success criteria
- Runs end to end on 3 test sites without crashing
- Each reported issue can be verified manually
- The report downloads correctly
- A 5-page check completes in under 2 minutes