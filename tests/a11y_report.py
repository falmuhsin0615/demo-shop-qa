"""Collects axe-core results across tests and writes one readable HTML audit report."""
from __future__ import annotations

import html
import json
from datetime import datetime
from pathlib import Path

REPORT_DIR = Path(__file__).resolve().parent.parent / "reports"
IMPACT_ORDER = ["critical", "serious", "moderate", "minor"]

_results: list[dict] = []


def record(page_name: str, url: str, violations: list[dict]) -> None:
    _results.append({"page": page_name, "url": url, "violations": violations})


def _badge(impact: str) -> str:
    return f'<span class="badge {html.escape(impact)}">{html.escape(impact)}</span>'


def write_report() -> None:
    if not _results:
        return
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    (REPORT_DIR / "accessibility-results.json").write_text(json.dumps(_results, indent=2), encoding="utf-8")

    totals = {level: 0 for level in IMPACT_ORDER}
    for page in _results:
        for v in page["violations"]:
            totals[v.get("impact") or "minor"] += len(v["nodes"])

    summary_cells = "".join(f"<td>{_badge(k)} {totals[k]}</td>" for k in IMPACT_ORDER)
    sections = []
    for page in _results:
        rows = []
        ordered = sorted(page["violations"], key=lambda v: IMPACT_ORDER.index(v.get("impact") or "minor"))
        for v in ordered:
            targets = "<br>".join(
                html.escape(", ".join(t if isinstance(t, str) else " >>> ".join(t) for t in n["target"]))
                for n in v["nodes"][:5]
            )
            more = f"<br><em>+{len(v['nodes']) - 5} more</em>" if len(v["nodes"]) > 5 else ""
            wcag = ", ".join(t for t in v.get("tags", []) if t.startswith("wcag") and t[4:5].isdigit() and len(t) > 6)
            standard = f"WCAG {wcag}" if wcag else ("Best practice" if "best-practice" in v.get("tags", []) else "")
            rows.append(
                f"<tr><td>{_badge(v.get('impact') or 'minor')}</td>"
                f"<td><strong>{html.escape(v['help'])}</strong><br><small>{html.escape(v['id'])}"
                f"{' · ' + html.escape(standard) if standard else ''}</small></td>"
                f"<td>{len(v['nodes'])}</td><td><code>{targets}</code>{more}</td>"
                f"<td><a href=\"{html.escape(v['helpUrl'])}\">How to fix</a></td></tr>"
            )
        body = (
            "<table><tr><th>Impact</th><th>Issue</th><th>Elements</th><th>Where</th><th></th></tr>"
            + "".join(rows) + "</table>"
            if rows else "<p class='ok'>No violations found.</p>"
        )
        sections.append(f"<h2>{html.escape(page['page'])} <small>{html.escape(page['url'])}</small></h2>{body}")

    doc = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Accessibility Audit Report</title>
<style>
body{{font-family:system-ui,sans-serif;max-width:1100px;margin:2rem auto;padding:0 1rem;color:#1f2328}}
table{{border-collapse:collapse;width:100%;margin:.5rem 0 2rem}}
th,td{{border:1px solid #d0d7de;padding:.5rem;text-align:left;vertical-align:top;font-size:.9rem}}
th{{background:#f6f8fa}} code{{font-size:.8rem;word-break:break-all}} h2 small{{color:#656d76;font-weight:400;font-size:.8rem}}
.badge{{display:inline-block;padding:.1rem .45rem;border-radius:1rem;font-size:.75rem;font-weight:600;color:#fff}}
.critical{{background:#b42318}} .serious{{background:#c4320a}} .moderate{{background:#9a6700}} .minor{{background:#57606a}}
.ok{{color:#1a7f37;font-weight:600}}
</style></head><body>
<h1>Accessibility Audit Report</h1>
<p>Automated scan with axe-core against WCAG 2.0, 2.1 and 2.2 (levels A and AA) plus axe best-practice rules on {len(_results)} pages,
{datetime.now():%d %b %Y %H:%M}. Automated tools find roughly a third of accessibility issues; a full audit adds
manual keyboard and screen-reader checks.</p>
<table><tr><th colspan="4">Affected elements by impact</th></tr><tr>{summary_cells}</tr></table>
{''.join(sections)}
</body></html>"""
    (REPORT_DIR / "accessibility-report.html").write_text(doc, encoding="utf-8")
