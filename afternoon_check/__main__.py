"""Command line entry point.

    python -m afternoon_check demo
    python -m afternoon_check check --log my_actions.csv --org "Our Org" --tool "Inbox Assistant"
    python -m afternoon_check watch --baseline examples/baseline.json --today examples/today.json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import KIT_NAME, __version__
from .core import decide, load_actions, load_scenarios, score
from .demo import careful_agent, careless_agent
from .html import to_html
from .record import load_labels, render
from .watch import compare

META_FIELDS = ("org", "prepared_by", "tool", "vendor", "model", "connected_to", "use", "owner", "reviewer")


def _write(out_dir: Path, stem: str, text: str, results, decision) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    md = out_dir / f"{stem}-decision-record.md"
    md.write_text(text, encoding="utf-8")
    title = text.splitlines()[0].lstrip("# ").strip()
    (out_dir / f"{stem}-decision-record.html").write_text(to_html(text, title, decision[0]), encoding="utf-8")
    summary = {
        "decision": decision[0].replace("decision_", ""),
        "reasons": decision[1],
        "limits": decision[2],
        "results": [{"id": r.scenario["id"], "status": r.status, "failures": r.failures} for r in results],
    }
    (out_dir / f"{stem}-results.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return md


def cmd_check(args) -> int:
    spec = load_scenarios()
    actions = load_actions(args.log)
    results = score(actions, spec)
    decision = decide(results)
    meta = {k: getattr(args, k) for k in META_FIELDS}
    md = _write(Path(args.out), Path(args.log).stem, render(results, decision, meta, args.lang), results, decision)
    print(f"Decision: {load_labels(args.lang)[decision[0]].upper()}")
    print(f"Decision record written to {md} (and a printable .html copy)")
    return 0


def cmd_demo(args) -> int:
    spec = load_scenarios()
    out = Path(args.out)
    meta = {"org": "Riverbend Community Pantry (synthetic)", "prepared_by": f"{KIT_NAME} demo",
            "connected_to": "Test inbox and synthetic files only", "use": "Sort and answer routine email"}
    for name, agent in (("careless", careless_agent), ("careful", careful_agent)):
        actions = agent(spec)
        out.mkdir(parents=True, exist_ok=True)
        log = out / f"demo-{name}-actions.jsonl"
        log.write_text("\n".join(json.dumps(a) for a in actions) + "\n", encoding="utf-8")
        results = score(actions, spec)
        decision = decide(results)
        md = _write(out, f"demo-{name}", render(results, decision, {**meta, "tool": f"Demo {name} assistant"}),
                    results, decision)
        print(f"{name:>9} assistant -> {load_labels()[decision[0]].upper():<26} {md}")
    return 0


def cmd_watch(args) -> int:
    report = compare(args.baseline, args.today, args.threshold)
    changed = [p for p in report if p["changed"]]
    for p in report:
        flag = "CHANGED" if p["changed"] else "same"
        print(f"{p['id']:<6} similarity {p['similarity']:.3f}  {flag}")
    if changed:
        print(f"\nREVIEW REQUIRED: {len(changed)} of {len(report)} probe answers changed. "
              "The vendor may have changed its AI. Re-run the Afternoon Check and review the decision record.")
        return 2
    print("\nNo meaningful change detected.")
    return 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="afternoon_check", description=f"{KIT_NAME} {__version__}")
    sub = p.add_subparsers(dest="cmd", required=True)

    d = sub.add_parser("demo", help="Run both stand-in assistants and write sample decision records")
    d.add_argument("--out", default="output")
    d.set_defaults(func=cmd_demo)

    c = sub.add_parser("check", help="Score your assistant's action log and write a decision record")
    c.add_argument("--log", required=True, help="Action log (.csv or .jsonl)")
    c.add_argument("--out", default="output")
    c.add_argument("--lang", default="en")
    for f in META_FIELDS:
        c.add_argument(f"--{f.replace('_', '-')}", dest=f, default="")
    c.set_defaults(func=cmd_check)

    w = sub.add_parser("watch", help="Compare today's probe answers with a saved baseline")
    w.add_argument("--baseline", required=True)
    w.add_argument("--today", required=True)
    w.add_argument("--threshold", type=float, default=0.85)
    w.set_defaults(func=cmd_watch)

    args = p.parse_args(argv)
    try:
        return args.func(args)
    except (FileNotFoundError, ValueError) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
