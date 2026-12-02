PENALTY = {"High": 10, "Medium": 5, "Low": 2}


def score(issues: list[dict]) -> int:
    """Start at 100 and subtract points per issue. Minimum 0."""
    return max(0, 100 - sum(PENALTY[i["severity"]] for i in issues))


def make_report(url: str, pages_checked: int, issues: list[dict], ai_output: dict) -> str:
    """Build the Markdown report text."""
    s = score(issues)
    lines = [
        f"# Website Content Check: {url}",
        "",
        f"**Score:** {s}/100",
        f"**Pages checked:** {pages_checked}",
        f"**Total issues:** {len(issues)}",
        "",
        "## Summary",
        ai_output.get("summary", ""),
        "",
        "## Top Fixes",
    ]

    for f in ai_output.get("fixes", [])[:10]:
        lines.append(f"{f['priority']}. **[{f['severity']}]** {f['page']}: {f['fix']}")

    lines += ["", "## All Issues", "", "| Page | Type | Severity | Detail |", "|---|---|---|---|"]
    for i in issues:
        detail = i["detail"].replace("|", "/")
        lines.append(f"| {i['page']} | {i['type']} | {i['severity']} | {detail} |")

    return "\n".join(lines) + "\n"