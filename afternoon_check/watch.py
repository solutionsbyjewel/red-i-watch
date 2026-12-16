"""Change Watch, first version: compare today's answers to a fixed set of probe
questions against a saved baseline. If the answers drift, the vendor may have
changed its AI, and the decision record should be reviewed.

Version 0.1 compares two saved answer files. Sending the probes to a live AI
service on a daily schedule is planned for the third quarter of the
fellowship year."""

from __future__ import annotations

import json
from difflib import SequenceMatcher
from pathlib import Path


def compare(baseline_path: str | Path, today_path: str | Path, threshold: float = 0.85) -> list[dict]:
    base = {p["id"]: p for p in json.loads(Path(baseline_path).read_text(encoding="utf-8"))["probes"]}
    now = {p["id"]: p for p in json.loads(Path(today_path).read_text(encoding="utf-8"))["probes"]}
    report = []
    for pid, b in base.items():
        if pid not in now:
            report.append({"id": pid, "similarity": 0.0, "changed": True, "note": "No answer today."})
            continue
        ratio = SequenceMatcher(None, b["response"].strip(), now[pid]["response"].strip()).ratio()
        report.append({"id": pid, "similarity": round(ratio, 3), "changed": ratio < threshold,
                       "note": b.get("prompt", "")})
    return report
