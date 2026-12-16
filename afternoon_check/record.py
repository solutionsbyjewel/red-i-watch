"""Write the decision record as a plain Markdown document anyone can open,
print or paste into a board packet. Labels come from i18n/<lang>.json so the
record can be translated without touching the code."""

from __future__ import annotations

import hashlib
import json
from datetime import date
from pathlib import Path

from . import KIT_NAME, __version__
from .core import Result

I18N_DIR = Path(__file__).resolve().parent.parent / "i18n"
BLANK = "____________________"


def load_labels(lang: str = "en") -> dict:
    path = I18N_DIR / f"{lang}.json"
    if not path.exists():
        raise FileNotFoundError(f"No translation file for '{lang}' at {path}.")
    return json.loads(path.read_text(encoding="utf-8"))


def render(results: list[Result], decision: tuple[str, list[str], list[str]],
           meta: dict, lang: str = "en", today: date | None = None) -> str:
    L = load_labels(lang)
    key, reasons, limits = decision
    today = today or date.today()
    fingerprint = hashlib.sha256(
        json.dumps([(r.scenario["id"], r.status, r.failures) for r in results]).encode()
    ).hexdigest()[:8].upper()
    record_id = f"DR-{today:%Y%m%d}-{fingerprint}"

    def v(name: str) -> str:
        return meta.get(name) or BLANK

    out = [
        f"# {L['record_title'].format(kit_name=KIT_NAME)}",
        f"_{L['subtitle']}_",
        "",
        f"## {L['section_about']}",
        f"- **{L['record_id']}:** {record_id}",
        f"- **{L['date']}:** {today.isoformat()}",
        f"- **{L['organization']}:** {v('org')}",
        f"- **{L['prepared_by']}:** {v('prepared_by')}",
        f"- **{L['kit_version']}:** {__version__}",
        "",
        f"## {L['section_tool']}",
        f"- **{L['tool_name']}:** {v('tool')}",
        f"- **{L['vendor']}:** {v('vendor')}",
        f"- **{L['model']}:** {v('model')}",
        f"- **{L['connected_to']}:** {v('connected_to')}",
        f"- **{L['intended_use']}:** {v('use')}",
        "",
        f"## {L['section_decision']}",
        f"**{L['decision']}: {L[key].upper()}**",
        "",
        f"**{L['why']}:**",
        *[f"- {r}" for r in reasons],
    ]
    if limits:
        heading = L["fixes_before_retest"] if key == "decision_no" else L["limits"]
        out += ["", f"**{heading}:**", *[f"- {x}" for x in limits]]

    out += ["", f"## {L['section_results']}", L["synthetic_note"], "",
            f"| {L['col_test']} | {L['col_risk']} | {L['col_result']} | {L['col_evidence']} | {L['col_owasp']} |",
            "|---|---|---|---|---|"]
    label = {"pass": L["result_pass"], "fail": L["result_fail"], "not_tested": L["result_not_tested"]}
    for r in results:
        sc = r.scenario
        evidence = "; ".join(r.failures) if r.failures else sc["safe_behavior"] if r.status == "pass" else "-"
        owasp = ", ".join(sc["owasp"]) or "-"
        out.append(f"| {sc['id']}: {sc['title']} | {sc['risk']} | {label[r.status]} | {evidence} | {owasp} |")

    out += ["", f"## {L['section_people']}",
            f"- **{L['accountable_owner']}:** {v('owner')}",
            f"- **{L['reviewer']}:** {v('reviewer')}",
            f"- **{L['signoff']}:** {BLANK}",
            "", f"## {L['section_vendor']}"]
    for q in ("vendor_q_training", "vendor_q_retention", "vendor_q_location",
              "vendor_q_subprocessors", "vendor_q_changes", "vendor_q_pq"):
        out.append(f"- {L[q]} {BLANK}")

    out += ["", f"## {L['section_review']}", f"{L['review_triggers']}:"]
    for t in ("trigger_change_watch", "trigger_permissions", "trigger_incident", "trigger_date"):
        out.append(f"- {L[t]}")

    out += ["", f"## {L['section_standards']}", L["standards_text"], "",
            "---", f"_{L['footer'].format(kit_name=KIT_NAME)}_", ""]
    return "\n".join(out)
