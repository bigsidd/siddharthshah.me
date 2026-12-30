#!/usr/bin/env python3
"""Write public/projects/index.html from projects.json, public/404.html, and the shared parts of the homepage.

    python3 scripts/build-projects.py

Adding a project is one entry in projects.json plus its cover, covers/<key>.html. The order in
projects.json is the order in the deck: strongest first. Every field is required:
  key     short id; also names the cover
  name    shown on the card
  tag     the subtitle under the name on the card: what it is, 7 words at most
  label   two or three words on what it is; says "sample data" when the pictures use it
  line    one sentence on what it does, 20 words at most
  href    its page here (/projects/<slug>/ or /os/), or a full URL when it has its own site
  ground  the card's colour, #RRGGBB, also the top of its page
  ink     the text colour on it, at least 4.5:1
  alt     describes the cover

A cover is one picture that reads at 184px wide: markup in covers/<key>.html, styled in
public/brand/cards.css, with any JPEG beside it.
"""
import json
import re

from kit import PUBLIC, ROOT, asset, colours, copy_covers, cover, esc, external, face, go, page, projects, script, slide, write

MAX_LINE_WORDS = 20
MAX_TAG_WORDS = 7


def luminance(colour):
    parts = [int(colour[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    r, g, b = (c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in parts)
    return .2126 * r + .7152 * g + .0722 * b


hand, opened = [], []
for p in projects:
    assert len(p["line"].split()) <= MAX_LINE_WORDS, f"{p['name']}: line is over {MAX_LINE_WORDS} words"
    assert 0 < len(p["tag"].split()) <= MAX_TAG_WORDS, f"{p['name']}: tag must be 1 to {MAX_TAG_WORDS} words"
    dark, light = sorted((luminance(p["ground"]), luminance(p["ink"])))
    assert (light + .05) / (dark + .05) >= 4.5, f"{p['name']}: ink on ground is under 4.5:1"
    data = esc(json.dumps({"g": p["ground"], "o": p["ink"], "n": p["name"], "l": p["label"], "d": p["line"],
                           "u": p["href"], "x": external(p)}, ensure_ascii=False))
    hand.append(f'<button type="button" class="cd k-{p["key"]}" data-k="{p["key"]}" data-u="{p["href"]}" data-d="{data}" '
                f'style="{colours(p, True)}" aria-label="{esc(p["name"])}: {esc(p["tag"])}">{face(p)}</button>')
    away = ' target="_blank" rel="noopener"' if external(p) else ""
    opened.append(f'<a class="open k-{p["key"]}" href="{p["href"]}" style="{colours(p)}"{away}><div class="tx"><p class="label">{esc(p["label"])}</p>'
                  f'<h2>{esc(p["name"])}</h2><p>{esc(p["line"])}</p>{go(p)}</div>'
                  f'<div class="pic" role="img" aria-label="{esc(p["alt"])}"><div class="o">{cover(p)}</div></div></a>')

copy_covers()
body = (ROOT / "scripts" / "projects.template.html").read_text(encoding="utf-8").strip()
body = body.replace("{{HAND}}", "".join(hand)).replace("{{OPEN}}", "\n".join(opened))
page("/projects/", "Projects · Siddharth Shah",
     "Products Siddharth Shah works on with others, and tools made along the way: MoMoney, WiWo, High Leverage Research, Midwatch, Scout, Monday Move and os.",
     "Projects", body, script("lamp.js") + "\n" + script("deck.js"), og_title="From the lab")

page("/404.html", "Page not found · Siddharth Shah", "This page doesn’t exist.", "",
     '<header class="top"><h1>This page doesn’t exist</h1><p class="lede">The link may be old, or the address may have a typo.</p></header>\n'
     '<nav class="end left" aria-label="Pages"><a class="m" href="/"><span>Home</span></a><a class="m" href="/projects/"><span>Projects</span></a>'
     '<a class="m" href="/resume/"><span>Resume</span></a><a class="m" href="mailto:hello@siddharthshah.me"><span>Email me</span></a></nav>', robots="noindex")

# the homepage is written by hand, apart from the slide between these markers and the versions of its shared files
home = PUBLIC / "index.html"
text, n = re.subn(r"(<!-- slide -->).*?(<!-- /slide -->)", lambda m: f"{m[1]}\n{slide()}\n{m[2]}", home.read_text(encoding="utf-8"), flags=re.S)
assert n == 1, "index.html needs one <!-- slide --> block"
for name in ("tokens.css", "og.png"):
    text, n = re.subn(rf"/brand/{re.escape(name)}(\?v=\w+)?(?=\")", asset(name), text)
    assert n == 1, f"index.html needs one link to {name}"
write(home, text)
