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


def main() -> None:
    user = fetch_stats()
    commits = user["contributionsCollection"]["totalCommitContributions"]
    total_prs = user["pullRequests"]["totalCount"]
    merged_prs = user["mergedPRs"]["totalCount"]
    open_prs = user["openPRs"]["totalCount"]

    new_block = (
        "<!-- stats-badges:start -->\n"
        f'    <img src="https://img.shields.io/badge/{YEAR}_Public_Commits-{commits}-E0AF68?style=for-the-badge&logo=git&logoColor=1A1B26" alt="{commits} public commits in {YEAR}"/>\n'
        f'    <img src="https://img.shields.io/badge/Public_PRs-{total_prs}-7AA2F7?style=for-the-badge&logo=github&logoColor=white" alt="{total_prs} public pull requests"/>\n'
        f'    <img src="https://img.shields.io/badge/Merged_PRs-{merged_prs}-9ECE6A?style=for-the-badge&logo=git&logoColor=1A1B26" alt="{merged_prs} merged pull requests"/>\n'
        f'    <img src="https://img.shields.io/badge/Open_PRs-{open_prs}-BB9AF7?style=for-the-badge&logo=github&logoColor=white" alt="{open_prs} open pull requests"/>\n'
        "    <!-- stats-badges:end -->"
    )

    readme_path = Path("README.md")
    text = readme_path.read_text(encoding="utf-8")
    updated, count = re.subn(
        r"<!-- stats-badges:start -->.*?<!-- stats-badges:end -->",
        new_block,
        text,
        flags=re.DOTALL,
    )
    if count != 1:
        raise RuntimeError("Could not find unique stats-badges markers in README.md")

    if updated != text:
        readme_path.write_text(updated, encoding="utf-8")
        print(f"Updated stats: commits={commits}, total_prs={total_prs}, merged={merged_prs}, open={open_prs}")
    else:
        print("Stats unchanged.")


if __name__ == "__main__":
    main()
