"""Refresh the named fields in the profile artwork from lowlighter/metrics JSON."""

import json
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

SVG = Path("github-metrics.svg")
# The calendar supplies five contribution levels as GitHub colors.
DAY_BARS = {
    "#ebedf0": (4, "#8393a4"),
    "#9be9a8": (12, "#589ed5"),
    "#40c463": (20, "#3784c5"),
    "#30a14e": (28, "#2477bf"),
    "#216e39": (36, "#1969b5"),
}


def refresh(data):
    user = data["user"]
    computed = data["computed"]
    pulls = user["contributionsCollection"]["totalPullRequestContributions"]
    contributed = user["repositoriesContributedTo"]["totalCount"]

    ET.register_namespace("", "http://www.w3.org/2000/svg")
    parser = ET.XMLParser(target=ET.TreeBuilder(insert_comments=True))
    tree = ET.parse(SVG, parser=parser)
    fields = {node.get("id"): node for node in tree.iter() if node.get("id")}
    fields["commits"].text = f"{computed['commits']:,d}"
    fields["pulls"].text = f"{pulls:,d}"
    fields["contributed"].text = f"{contributed:,d}"
    fields["repo-unit"].text = " repo" if contributed == 1 else " repos"
    amount, unit = computed["diskUsage"].split()
    fields["storage"].text = amount
    fields["storage-unit"].text = f" {unit}"
    for bar, day in zip(fields["days"], computed["calendar"], strict=True):
        height, color = DAY_BARS[day["color"].lower()]
        bar.set("height", str(height))
        bar.set("fill", color)

    # Only the selected aggregates and calendar levels belong in the public SVG.
    SVG.write_bytes(ET.tostring(tree.getroot(), encoding="utf-8") + b"\n")


if __name__ == "__main__":
    refresh(json.loads(Path(sys.argv[1]).read_bytes()))
