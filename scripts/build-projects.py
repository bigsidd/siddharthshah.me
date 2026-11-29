#!/usr/bin/env python3
"""Write public/projects/index.html from projects.json.

Adding a project is one entry in projects.json, then: python3 scripts/build-projects.py
The order in projects.json is the order on the page: strongest proof first.
Fields: name; story (one paragraph, at most 70 words: open with the problem, name the
option you rejected, end on one checkable fact); status (live | preview | building |
soon | retired); year; href (a path on this site when the project has earned its own
page, a full URL for its own site, or null when it isn't public yet); credit (optional,
a short plain label such as "Built at work". Rows with the same credit form one section under that label, shown first, and show the year only; rows without one follow under "Built on my own". Never a company name); links (optional, a list of {label, url} that replaces href when a row needs more than one outbound link);
polaroid ({img, alt}, only for a project without a case study yet: its photo on the folder at the top of
the page. A project with a case study takes the polaroid from its page.json; see build-case-studies.py).
"""
import html
import json
import pathlib
import re
import shutil

from polaroid import check_polaroid

ROOT = pathlib.Path(__file__).resolve().parent.parent
STATUSES = {"live": "Live", "preview": "Preview", "building": "Building", "soon": "Soon", "retired": "Retired"}
MAX_WORDS = 70
MAX_CREDIT_CHARS = 30
OWN_HEADING = "Built on my own"
GROUP_INTROS = {"Built at work": "Built inside a team at work. Ask me and I'll walk you through any of them."}
esc = html.escape

projects = json.loads((ROOT / "projects.json").read_text())
for p in projects:
    assert p["status"] in STATUSES, f"{p['name']}: unknown status {p['status']!r}"
    words = len(p.get("story", "").split())
    assert words, f"{p['name']}: needs a story"
    assert words <= MAX_WORDS, f"{p['name']}: story is {words} words, the cap is {MAX_WORDS}"
    credit = p.get("credit")
    assert credit is None or (isinstance(credit, str) and 0 < len(credit) <= MAX_CREDIT_CHARS), \
        f"{p['name']}: credit must be 1 to {MAX_CREDIT_CHARS} characters"


def link(p):
    if p.get("links"):
        return "&emsp;".join(
            f'<a class="go" href="{esc(l["url"])}">{esc(l["label"])}&nbsp;<span class="ar" aria-hidden="true">↗</span>'
            f'<span class="sr"> (opens in a new site)</span></a>' for l in p["links"])
    href = p.get("href")
    if not href:
        return ""
    if href.startswith("http"):
        host = href.split("//", 1)[1].rstrip("/")
        return (f'<a class="go" href="{esc(href)}">{esc(host)}&nbsp;<span class="ar" aria-hidden="true">↗</span>'
                f'<span class="sr"> (opens its own site)</span></a>')
    return f'<a class="go" href="{esc(href)}">Read the page&nbsp;<span class="ar" aria-hidden="true">→</span></a>'


def row(p):
    # A credited row sits under its group heading, so it shows the year only; the others show year and status.
    status = "" if p.get("credit") else f'<span>{STATUSES[p["status"]]}</span>'
    return (f'<li><p class="meta"><span>{p["year"]}</span>{status}</p>'
            f'<div><h3>{esc(p["name"])}</h3><p class="story">{esc(p["story"])}</p>{link(p)}</div></li>')


def groups(items):
    """Credited rows form one section each, first; every other row follows under OWN_HEADING."""
    order = []
    for p in items:
        key = p.get("credit")
        if key not in order:
            order.append(key)
    order.sort(key=lambda k: k is None)  # credited groups first, in first-appearance order
    out = []
    for key in order:
        rows = [p for p in items if p.get("credit") == key]
        heading = key or OWN_HEADING
        intro = f'<p class="gi">{esc(GROUP_INTROS[key])}</p>' if key in GROUP_INTROS else ""
        out.append(f'<section class="grp"><h2 class="gh">{esc(heading)}</h2>{intro}<ol>\n'
                   + "\n".join(row(p) for p in rows) + "\n</ol></section>")
    return "\n".join(out)


def polaroid(p):
    """Copy the project's square photo next to the page and return its public path."""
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
    assert p.get("href"), f"{p['name']}: a project in the folder needs an href or links"
    return p["href"]


def folder(items):
    """The folder's prints: one polaroid per project, in page order. Paper sheets stay in the folder."""
    papers = [(.05, -.04, .9, .955, -1.6), (.062, .004, .94, .93, 1.1), (.055, .036, .86, .96, -.5)]
    out = "".join(f'<div class="fpaper{" ruled" if i == 2 else ""}" aria-hidden="true" style="left:{(.5 + dx - w / 2) * 100:.2f}%;'
                  f'top:{(.5 + dy - h / 2) * 100:.2f}%;width:{w * 100:.1f}%;height:{h * 100:.1f}%;transform:rotate({r}deg)"></div>'
                  for i, (dx, dy, w, h, r) in enumerate(papers))
    prints = []
    for p in items:
        src, alt = polaroid(p)
        # The label drops "Built" so it fits the smallest polaroid: "At work · 2026", "On my own · 2026".
        sub = re.sub(r"^Built ", "", p.get("credit") or OWN_HEADING)
        sub = sub[:1].upper() + sub[1:]
        href = target(p)
        out_link = href.startswith("http")
        arrow = '&nbsp;<span class="ar" aria-hidden="true">↗</span><span class="sr"> (opens its own site)</span>' if out_link else ""
        prints.append(f'<a class="print" href="{esc(href)}" tabindex="-1" aria-hidden="true"><div class="in">'
                      f'<img src="{src}" alt="{esc(alt)}" width="640" height="640" loading="lazy" decoding="async">'
                      f'<b>{esc(p["name"])}{arrow}</b><small>{esc(sub)} · {p["year"]}</small></div></a>')
    return out, "\n".join(prints)


PRINTS = ROOT / "public" / "projects" / "polaroids"
if PRINTS.exists():
    shutil.rmtree(PRINTS)
template = (ROOT / "scripts" / "projects.template.html").read_text()
out = ROOT / "public" / "projects" / "index.html"
out.parent.mkdir(exist_ok=True)
papers, prints = folder(projects)
page = template.replace("{{GROUPS}}", groups(projects)).replace("{{PAPERS}}", papers).replace("{{PRINTS}}", prints)
out.write_text(page.replace("{{COUNT}}", str(len(projects))))
print(f"Wrote {out.relative_to(ROOT)} with {len(projects)} projects")
