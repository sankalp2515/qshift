"""Write the self-contained HTML report.

The page is the compiled UI (`qshift/ui/app.html`, built from `web/`) with the view
model embedded as JSON. It needs no network and no server: open it from disk, attach
it to a review, or publish it on GitHub Pages.
"""

from __future__ import annotations

import html
import json
from pathlib import Path

from . import model as model_mod

UI_FILE = Path(__file__).resolve().parent / "ui" / "app.html"
_MARK = "<!--qshift:boot-->"


class UiMissing(RuntimeError):
    pass


def ui_template() -> str:
    if not UI_FILE.is_file():
        raise UiMissing(f"UI bundle not found at {UI_FILE}. Build it with: cd web && npm ci && npm run build")
    return UI_FILE.read_text(encoding="utf-8")


def page(boot: dict, title: str) -> str:
    """The UI page with a boot payload embedded (report or studio)."""
    text = ui_template()
    payload = f'<script id="qshift-boot" type="application/json">{model_mod.to_json(boot)}</script>'
    if _MARK in text:
        text = text.replace(_MARK, payload, 1)
    else:
        text = text.replace("</head>", payload + "</head>", 1)
    return text.replace("<title>QShift</title>", f"<title>{html.escape(title)}</title>", 1)


def _noscript(m: dict) -> str:
    """Plain summary for readers without JavaScript (and for text-only screeners)."""
    head = m["headline"]
    rows = []
    for ob in m["obligations"]:
        v = m.get("verdict") or {}
        a = (v.get("slm") or {}).get(ob["id"], "MISSING")
        b = (v.get("plms") or {}).get(ob["id"], "MISSING")
        rows.append(f"<li>{html.escape(ob['id'])} {html.escape(ob['text'])}: SLM {a}, QPLMS {b}</li>")
    return (f"<noscript><h1>QShift: {html.escape(head['title'])}</h1><p>{html.escape(head['sentence'])}</p>"
            f"<ul>{''.join(rows)}</ul></noscript>")


def build(m: dict, links: list[dict] | None = None) -> str:
    """links: optional [{"label", "href", "current"}] shown in the rail, e.g. sibling reports on a site."""
    text = page({"mode": "report", "model": m, "links": links or []}, f"QShift: {m['headline']['title']} · {m['source']['name']}")
    return text.replace("<body>", "<body>" + _noscript(m), 1)


def write(path, m: dict, links: list[dict] | None = None) -> None:
    Path(path).write_text(build(m, links), encoding="utf-8")


def write_json(path, m: dict) -> None:
    Path(path).write_text(json.dumps(m, indent=2, sort_keys=True, ensure_ascii=False), encoding="utf-8")
