"""Refresh the named fields in the profile artwork from lowlighter/metrics JSON."""

import json
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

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
    computed = data["computed"]
    pulls = user["contributionsCollection"]["totalPullRequestContributions"]
    contributed = user["repositoriesContributedTo"]["totalCount"]

    ET.register_namespace("", "http://www.w3.org/2000/svg")
    parser = ET.XMLParser(target=ET.TreeBuilder(insert_comments=True))
    tree = ET.parse(SVG, parser=parser)
    fields = {node.get("id"): node for node in tree.iter() if node.get("id")}
    fields["commits"].text = f"{computed['commits']:,d}"
    fields["pulls"].text = f"{pulls:,d}"
    fields["contributed"].text = "1 repo" if contributed == 1 else f"{contributed:,d} repos"
    fields["storage"].text = computed["diskUsage"]
    for tile, day in zip(fields["days"], computed["calendar"], strict=True):
        tile.set("fill", DAY_COLORS[day["color"].lower()])

    # Only the selected aggregates and calendar colors belong in the public SVG.
    SVG.write_bytes(ET.tostring(tree.getroot(), encoding="utf-8") + b"\n")


if __name__ == "__main__":
    refresh(json.loads(Path(sys.argv[1]).read_bytes()))
