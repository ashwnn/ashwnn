"""Refresh the named fields in the profile artwork from lowlighter/metrics JSON."""

import json
import sys
from datetime import datetime
from pathlib import Path
from xml.etree import ElementTree as ET
from zoneinfo import ZoneInfo

SVG = Path("github-metrics.svg")
DAY_COLORS = {
    "#ebedf0": "#3b3232",
    "#9be9a8": "#9d4034",
    "#40c463": "#d45640",
    "#30a14e": "#f47b51",
    "#216e39": "#ffd09d",
}


def refresh(data):
    user = data["user"]
    activity = user["contributionsCollection"]
    computed = data["computed"]
    repos = computed["repositories"]
    counts = {
        "commits": computed["commits"],
        "pulls": activity["totalPullRequestContributions"],
        "repos": user["repositories"]["totalCount"],
        "followers": user["followers"]["totalCount"],
        "contributed": user["repositoriesContributedTo"]["totalCount"],
        "reviews": activity["totalPullRequestReviewContributions"],
        "issues": activity["totalIssueContributions"],
        "comments": user["issueComments"]["totalCount"],
        "stars": repos["stargazers"],
        "forks": repos["forks"],
        "watchers": repos["watchers"],
        "sponsors": user["sponsorshipsAsMaintainer"]["totalCount"],
        "releases": repos["releases"],
        "packages": user["packages"]["totalCount"],
    }

    ET.register_namespace("", "http://www.w3.org/2000/svg")
    parser = ET.XMLParser(target=ET.TreeBuilder(insert_comments=True))
    tree = ET.parse(SVG, parser=parser)
    fields = {node.get("id"): node for node in tree.iter() if node.get("id")}
    for name, count in counts.items():
        fields[name].text = f"{count:,d}"
    fields["contributed"].text += " repo" if counts["contributed"] == 1 else " repos"
    fields["storage"].text = computed["diskUsage"]
    fields["joined"].text = datetime.fromisoformat(user["createdAt"]).strftime("%b %Y")
    fields["updated"].text = datetime.now(ZoneInfo("America/Vancouver")).strftime("%d %b %Y")
    license_id = computed["licenses"]["favorite"]
    preference = f"Preferred license is {license_id}." if license_id else "No license preference."
    fields["description"].text = (
        "A flock of birds crosses a red sun above a Gothic city. "
        f"GitHub statistics include private contributions. {preference}"
    )
    for tile, day in zip(fields["days"], computed["calendar"], strict=True):
        tile.set("fill", DAY_COLORS[day["color"].lower()])

    # Only the selected aggregates and calendar colors belong in the public SVG.
    SVG.write_bytes(ET.tostring(tree.getroot(), encoding="utf-8") + b"\n")


if __name__ == "__main__":
    refresh(json.loads(Path(sys.argv[1]).read_bytes()))
