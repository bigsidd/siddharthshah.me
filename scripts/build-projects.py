#!/usr/bin/env python3
"""Write public/projects/index.html from projects.json.

Adding a project is one entry in projects.json, then: python3 scripts/build-projects.py
The order in projects.json is the order on the page: strongest proof first.

The page is one folder of polaroids, one per project: a square photo, the name, a short label
and a one-line result. Without JS the polaroids are laid out as a grid, so the page reads fully.

Fields: name; result (what happened, at most 12 words, shown under the polaroid); status
(live | preview | building | soon | retired); year; href (the project's case study at
/projects/<slug>/, a path on this site, or a full URL for its own site); credit (optional, a
short plain label such as "Built at work", never a company name; without one the label says
"On my own"); links (optional, a list of {label, url}; the first is where the polaroid goes);
story (optional, not shown: draft copy for a project's future case study); polaroid ({img, alt},
only for a project without a case study yet. A project with a case study takes its polaroid
from its page.json; see build-case-studies.py).
"""
import html
import json
import pathlib
import re
import shutil

from polaroid import check_polaroid

ROOT = pathlib.Path(__file__).resolve().parent.parent
STATUSES = {"live": "Live", "preview": "Preview", "building": "Building", "soon": "Soon", "retired": "Retired"}
MAX_RESULT_WORDS = 12
MAX_CREDIT_CHARS = 30
PAPERS = [(.05, -.04, .9, .955, -1.6), (.062, .004, .94, .93, 1.1), (.055, .036, .86, .96, -.5)]
esc = html.escape

projects = json.loads((ROOT / "projects.json").read_text())
for p in projects:
    assert p["status"] in STATUSES, f"{p['name']}: unknown status {p['status']!r}"
    words = len(p.get("result", "").split())
    assert 0 < words <= MAX_RESULT_WORDS, f"{p['name']}: result needs 1 to {MAX_RESULT_WORDS} words, it has {words}"
    credit = p.get("credit")
    assert credit is None or (isinstance(credit, str) and 0 < len(credit) <= MAX_CREDIT_CHARS), \
        f"{p['name']}: credit must be 1 to {MAX_CREDIT_CHARS} characters"


def tie(text):
    """Escape text and join its last two words with a no-break space, so no line ends on one lone word."""
    s = esc(text)
    head, sep, last = s.rpartition(" ")
    return f"{head}&nbsp;{last}" if sep and len(s.split()) >= 3 else s


def polaroid(p):
    """Copy the project's square photo next to the page and return its public path and alt text."""
    m = re.fullmatch(r"/projects/([a-z0-9-]+)/", p.get("href") or "")
    if m and (ROOT / "case-studies" / m.group(1) / "page.json").is_file():
        folder = ROOT / "case-studies" / m.group(1)
        b = json.loads((folder / "page.json").read_text()).get("polaroid")
        assert not p.get("polaroid"), f"{p['name']}: has a case study, so its polaroid lives in page.json"
    else:
        folder, b = ROOT, p.get("polaroid")
    img = check_polaroid(folder, b, p["name"])
    slug = re.sub(r"[^a-z0-9]+", "-", p["name"].lower()).strip("-")
    PRINTS.mkdir(parents=True, exist_ok=True)
    shutil.copy2(img, PRINTS / f"{slug}.jpg")
    return f"/projects/polaroids/{slug}.jpg", b["alt"]


def target(p):
    if p.get("links"):
        return p["links"][0]["url"]
    assert p.get("href"), f"{p['name']}: a project needs an href or links"
    return p["href"]


def label(p):
    """Work projects show where and when; my own show their state: "At work · 2026", "On my own · Live"."""
    if p.get("credit"):
        where = re.sub(r"^Built ", "", p["credit"])
        return f"{where[:1].upper()}{where[1:]} · {p['year']}"
    return f"On my own · {STATUSES[p['status']]}"


def prints(items):
    out = []
    for p in items:
        src, alt = polaroid(p)
        href = target(p)
        arrow = ('&nbsp;<span class="ar" aria-hidden="true">↗</span><span class="sr"> (opens its own site)</span>'
                 if href.startswith("http") else "")
        out.append(f'<li><a class="print" href="{esc(href)}"><span class="in">'
                   f'<img src="{src}" alt="{esc(alt)}" width="640" height="640" loading="lazy" decoding="async">'
                   f'<b>{esc(p["name"])}{arrow}</b><small>{esc(label(p))}</small>'
                   f'<span class="res">{tie(p["result"])}</span></span></a></li>')
    return "\n".join(out)


def papers():
    return "".join(f'<div class="fpaper{" ruled" if i == 2 else ""}" aria-hidden="true" style="left:{(.5 + dx - w / 2) * 100:.2f}%;'
                   f'top:{(.5 + dy - h / 2) * 100:.2f}%;width:{w * 100:.1f}%;height:{h * 100:.1f}%;transform:rotate({r}deg)"></div>'
                   for i, (dx, dy, w, h, r) in enumerate(PAPERS))


PRINTS = ROOT / "public" / "projects" / "polaroids"
if PRINTS.exists():
    shutil.rmtree(PRINTS)
template = (ROOT / "scripts" / "projects.template.html").read_text()
out = ROOT / "public" / "projects" / "index.html"
out.parent.mkdir(exist_ok=True)
page = (template.replace("{{PAPERS}}", papers()).replace("{{PRINTS}}", prints(projects))
        .replace("{{COUNT}}", str(len(projects))))
assert "{{" not in page, "unfilled placeholder"
out.write_text(page)
print(f"Wrote {out.relative_to(ROOT)} with {len(projects)} projects")
