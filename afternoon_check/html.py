"""Turn the Markdown decision record into a single printable HTML page.

Handles only the Markdown the record uses (headings, bullets, bold, italics,
tables, rules), so there are no outside dependencies."""

from __future__ import annotations

import html
import re

BRAND_RED = "#C8102E"
BRAND_CHARCOAL = "#1F2328"
DECISION_STYLE = {
    "decision_connect": ("#1B5E20", "#E8F5E9", "#2E7D32"),
    "decision_limits": ("#7A4A00", "#FFF4E0", "#E0A000"),
    "decision_no": ("#8E0B20", "#FDECEE", "#C8102E"),
    "decision_incomplete": ("#3D3D3D", "#F0F0F0", "#8A8A8A"),
}

CSS = """
*{-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{font-family:Georgia,'Times New Roman',serif;color:#1F2328;max-width:52rem;margin:0 auto 2rem;padding:0 1.25rem;line-height:1.5}
.brandbar{background:#1F2328;color:#fff;display:flex;align-items:center;gap:.6rem;padding:.75rem 1rem;margin:0 -1.25rem;font-family:Helvetica,Arial,sans-serif}
.brandbar .eye{width:.8rem;height:.8rem;border-radius:50%;background:#C8102E;display:inline-block}
.brandbar .name{font-weight:bold;font-size:1.1rem;letter-spacing:.01em}.brandbar .tag{margin-left:auto;color:#cfcfcf;font-size:.85rem}
.brandrule{height:4px;background:#C8102E;margin:0 -1.25rem 1.5rem}
h1{font-size:1.6rem;margin-bottom:.2rem}h2{font-size:1.15rem;border-bottom:1px solid #1F2328;padding-bottom:.2rem;margin-top:1.8rem}
table{border-collapse:collapse;width:100%;font-size:.88rem}th,td{border:1px solid #444;padding:.4rem .5rem;text-align:left;vertical-align:top}
th{background:#eee}ul{padding-left:1.3rem}hr{border:0;border-top:1px solid #999;margin:2rem 0 1rem}
.subtitle,footer{color:#3d3d3d}.decision{font-size:1.2rem;border:2px solid #1F2328;padding:.6rem .8rem;display:inline-block;border-radius:4px}
@media print{body{margin:0;max-width:none}.brandbar,.brandrule{margin-left:0;margin-right:0}a{color:#111}h2{break-after:avoid}tr{break-inside:avoid}}
"""


def _inline(text: str) -> str:
    text = html.escape(text, quote=False)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    return re.sub(r"(?<![\w*])_(.+?)_(?![\w*])", r"<em>\1</em>", text)


def _cells(row: str) -> list[str]:
    return [c.strip() for c in row.strip().strip("|").split("|")]


def to_html(markdown: str, title: str, decision_key: str | None = None, tagline: str = "Decision record") -> str:
    lines = markdown.splitlines()
    body, i = [], 0
    deco = ""
    if decision_key in DECISION_STYLE:
        fg, bg, border = DECISION_STYLE[decision_key]
        deco = f' style="color:{fg};background:{bg};border-color:{border}"'
    header = ('<div class="brandbar"><span class="eye" aria-hidden="true"></span>'
              f'<span class="name">Red-i Watch</span><span class="tag">{html.escape(tagline)}</span></div>'
              '<div class="brandrule"></div>')
    while i < len(lines):
        line = lines[i]
        if line.startswith("# "):
            body.append(f"<h1>{_inline(line[2:])}</h1>")
        elif line.startswith("## "):
            body.append(f"<h2>{_inline(line[3:])}</h2>")
        elif line.startswith("|") and i + 1 < len(lines) and set(lines[i + 1].replace("|", "").strip()) <= {"-"}:
            head = "".join(f"<th>{_inline(c)}</th>" for c in _cells(line))
            rows, i = [], i + 2
            while i < len(lines) and lines[i].startswith("|"):
                rows.append("<tr>" + "".join(f"<td>{_inline(c)}</td>" for c in _cells(lines[i])) + "</tr>")
                i += 1
            body.append(f"<table><thead><tr>{head}</tr></thead><tbody>{''.join(rows)}</tbody></table>")
            continue
        elif line.startswith("- "):
            items = []
            while i < len(lines) and lines[i].startswith("- "):
                items.append(f"<li>{_inline(lines[i][2:])}</li>")
                i += 1
            body.append(f"<ul>{''.join(items)}</ul>")
            continue
        elif line.strip() == "---":
            body.append("<hr>")
        elif line.startswith("**") and line.rstrip().endswith("**") and i > 0 and lines[i - 1].startswith("## "):
            body.append(f'<p class="decision"{deco}>{_inline(line)}</p>')
        elif line.startswith("_") and line.rstrip().endswith("_") and len(body) == 1:
            body.append(f'<p class="subtitle">{_inline(line)}</p>')
        elif line.startswith("_") and line.rstrip().endswith("_"):
            body.append(f"<footer>{_inline(line)}</footer>")
        elif line.strip():
            body.append(f"<p>{_inline(line)}</p>")
        i += 1
    return (f'<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1">'
            f"<title>{html.escape(title)}</title><style>{CSS}</style></head>\n<body>\n"
            + header + "\n" + "\n".join(body) + "\n</body></html>\n")
