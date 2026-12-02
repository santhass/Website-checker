import pandas as pd
import streamlit as st

from checker.crawler import crawl
from checker.issues import find_issues
from checker.agent import write_fixes
from checker.report import score, make_report

st.set_page_config(page_title="Website Content Checker", page_icon="🔍", layout="wide")
st.title("Website Content Checker Agent")
st.write("Enter a website address. The agent crawls the pages, finds problems, and suggests fixes.")

url = st.text_input("Website URL", placeholder="https://example.com")
max_pages = st.slider("Pages to check", min_value=1, max_value=10, value=5)

if st.button("Run check"):
    if not url.startswith(("http://", "https://")):
        st.error("Please enter a full address starting with https:// or http://")
    else:
        with st.status("Checking website...", expanded=True) as status:
            st.write("Crawling pages...")
            results = crawl(url, max_pages=max_pages)

            st.write(f"Crawled {len(results)} page(s). Finding issues...")
            issues = find_issues(results)

            st.write(f"Found {len(issues)} issue(s). Asking the agent for fixes...")
            ai_output = write_fixes(issues)

            status.update(label="Check complete", state="complete")

        st.session_state["report"] = {
            "url": url,
            "pages": len(results),
            "issues": issues,
            "ai_output": ai_output,
        }

# Show the last result. Stored in session_state so the download button doesn't erase it.
if "report" in st.session_state:
    data = st.session_state["report"]
    issues = data["issues"]
    ai_output = data["ai_output"]

    col1, col2, col3 = st.columns(3)
    col1.metric("Score", f"{score(issues)}/100")
    col2.metric("Pages checked", data["pages"])
    col3.metric("Issues", len(issues))

    st.subheader("Summary")
    st.write(ai_output.get("summary", ""))

    st.subheader("Top Fixes")
    if ai_output.get("fixes"):
        st.table(pd.DataFrame(ai_output["fixes"])[["priority", "severity", "page", "fix"]])
    else:
        st.success("No issues found.")

    st.subheader("All Issues")
    if issues:
        st.dataframe(pd.DataFrame(issues)[["page", "type", "severity", "detail"]], use_container_width=True)

    report_md = make_report(data["url"], data["pages"], issues, ai_output)
    st.download_button(
        "Download report (Markdown)",
        data=report_md,
        file_name="website_report.md",
        mime="text/markdown",
    )