"""Offline descriptive counts. Pass the folder of reviewed public files."""

import csv
import sys
from collections import Counter
from pathlib import Path

folder = Path(sys.argv[1])
labels = (folder / "emotions.txt").read_text(encoding="utf8").splitlines()
with (folder / "test.tsv").open(encoding="utf8") as f:
    groups = [
        tuple(labels[int(i)] for i in line.split("\t")[1].split(",")) for line in f
    ]
print("GoEmotions", len(groups), Counter(map(len, groups)))
print(
    "Most frequent exact pairs",
    Counter(g for g in groups if len(g) == 2).most_common(2),
)
with (folder / "summaryTable.csv").open(encoding="utf8", newline="") as f:
    rows = list(csv.DictReader(f))
for tag in ("ANG", "SAD", "HAP", "FEA", "DIS", "NEU", "Total"):
    selected = [
        row for row in rows if tag == "Total" or row["FileName"].split("_")[2] == tag
    ]
    print(
        tag,
        len(selected),
        *[
            sum(r[key] == r["FileName"].split("_")[2][0] for r in selected)
            for key in ("VoiceVote", "MultiModalVote")
        ],
    )
