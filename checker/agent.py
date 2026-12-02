import json
import os
from dotenv import load_dotenv

load_dotenv()

MODEL = "gpt-4o-mini"
SEVERITY_ORDER = {"High": 0, "Medium": 1, "Low": 2}

SYSTEM_PROMPT = """You are a website quality expert.
You receive a JSON list of problems found on a website.
Return a JSON object with two keys:
- "summary": two or three sentences describing the overall health of the site.
- "fixes": a list. Each item has "page", "type", "severity", "priority"
  (integer, 1 = most urgent), and "fix" (one or two plain-English sentences).
Order the fixes by priority. Return only the JSON object."""


def _fallback(issues: list[dict]) -> dict:
    """Used when no API key is set or the LLM call fails."""
    ordered = sorted(issues, key=lambda i: SEVERITY_ORDER[i["severity"]])
    fixes = [{
        "page": i["page"],
        "type": i["type"],
        "severity": i["severity"],
        "priority": n + 1,
        "fix": i["default_fix"],
    } for n, i in enumerate(ordered)]
    summary = f"{len(issues)} issue(s) found. Fixes are shown in priority order (AI summary unavailable)."
    return {"summary": summary, "fixes": fixes}


def write_fixes(issues: list[dict]) -> dict:
    """Return {'summary': str, 'fixes': list}. Uses the LLM if available, else fallback."""
    if not issues:
        return {"summary": "No issues found. The checked pages look healthy.", "fixes": []}

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or api_key == "your_key_here":
        return _fallback(issues)

    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)

        payload = [
            {k: i[k] for k in ("page", "type", "severity", "detail")}
            for i in issues
        ]

        for attempt in range(2):   # retry once if the JSON is invalid
            response = client.chat.completions.create(
                model=MODEL,
                response_format={"type": "json_object"},
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": json.dumps(payload)},
                ],
            )
            try:
                data = json.loads(response.choices[0].message.content)
                if isinstance(data.get("fixes"), list):
                    return data
            except json.JSONDecodeError:
                continue
    except Exception as e:
        print(f"Warning: AI call failed, using default fixes. Reason: {e}")

    return _fallback(issues)