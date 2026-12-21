import json
import os
import re
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

USERNAME = os.environ.get("GITHUB_USER", "ShivanshhhG")
TOKEN = os.environ["GITHUB_TOKEN"]
YEAR = datetime.now(timezone.utc).year

QUERY = f"""
query {{
  user(login: "{USERNAME}") {{
    contributionsCollection(from: "{YEAR}-01-01T00:00:00Z", to: "{YEAR}-12-31T23:59:59Z") {{
      totalCommitContributions
    }}
    pullRequests(first: 1) {{ totalCount }}
    mergedPRs: pullRequests(states: MERGED, first: 1) {{ totalCount }}
    openPRs: pullRequests(states: OPEN, first: 1) {{ totalCount }}
  }}
}}
"""


def fetch_stats() -> dict:
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY}).encode("utf-8"),
        headers={
            "Authorization": f"bearer {TOKEN}",
            "Content-Type": "application/json",
            "User-Agent": f"{USERNAME}-readme-stats",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if "errors" in data:
        raise RuntimeError(f"GraphQL errors: {data['errors']}")
    return data["data"]["user"]


def replace_svg_text(svg: str, element_id: str, value: str) -> str:
    pattern = rf'(<text id="{element_id}"[^>]*>).*?(</text>)'
    updated, count = re.subn(pattern, rf"\g<1>{value}\g<2>", svg, count=1)
    if count != 1:
        raise RuntimeError(f"Could not find SVG text element id={element_id}")
    return updated


def main() -> None:
    user = fetch_stats()
    commits = user["contributionsCollection"]["totalCommitContributions"]
    total_prs = user["pullRequests"]["totalCount"]
    merged_prs = user["mergedPRs"]["totalCount"]
    open_prs = user["openPRs"]["totalCount"]

    svg_path = Path("assets/impact.svg")
    svg = svg_path.read_text(encoding="utf-8")
    updated = re.sub(r"\d{4} PUBLIC COMMITS", f"{YEAR} PUBLIC COMMITS", svg, count=1)
    updated = replace_svg_text(updated, "stat-commits", str(commits))
    updated = replace_svg_text(updated, "stat-total-prs", str(total_prs))
    updated = replace_svg_text(updated, "stat-merged-prs", str(merged_prs))
    updated = replace_svg_text(updated, "stat-open-prs", str(open_prs))

    if updated != svg:
        svg_path.write_text(updated, encoding="utf-8")
        print(f"Updated impact.svg: commits={commits}, total_prs={total_prs}, merged={merged_prs}, open={open_prs}")
    else:
        print("Stats unchanged.")


if __name__ == "__main__":
    main()
