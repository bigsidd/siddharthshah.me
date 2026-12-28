#!/usr/bin/env python3
"""Write public/projects/index.html from projects.json, and the hand of cards on the homepage.

    python3 scripts/build-projects.py

Adding a project is one entry in projects.json plus its cover, covers/<key>.html. The order in
projects.json is the order in the deck: strongest first. Every field is required:
  key     short id; also names the cover
  name    shown on the card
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

from kit import PUBLIC, ROOT, asset, colours, copy_covers, cover, esc, external, face, go, page, projects, script, write

MAX_LINE_WORDS = 20


def luminance(colour):
    parts = [int(colour[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    r, g, b = (c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in parts)
    return .2126 * r + .7152 * g + .0722 * b


hand, opened, peek = [], [], []
middle = (len(projects) - 1) / 2
for i, p in enumerate(projects):
    assert len(p["line"].split()) <= MAX_LINE_WORDS, f"{p['name']}: line is over {MAX_LINE_WORDS} words"
    dark, light = sorted((luminance(p["ground"]), luminance(p["ink"])))
    assert (light + .05) / (dark + .05) >= 4.5, f"{p['name']}: ink on ground is under 4.5:1"
    data = esc(json.dumps({"g": p["ground"], "o": p["ink"], "n": p["name"], "l": p["label"], "d": p["line"],
                           "u": p["href"], "x": external(p)}, ensure_ascii=False))
    hand.append(f'<button type="button" class="cd k-{p["key"]}" data-k="{p["key"]}" data-u="{p["href"]}" data-d="{data}" '
                f'style="{colours(p, True)}" aria-label="{esc(p["name"])}">{face(p)}</button>')
    away = ' target="_blank" rel="noopener"' if external(p) else ""
    opened.append(f'<a class="open k-{p["key"]}" href="{p["href"]}" style="{colours(p)}"{away}><div class="tx"><p class="label">{esc(p["label"])}</p>'
                  f'<h2>{esc(p["name"])}</h2><p>{esc(p["line"])}</p>{go(p)}</div>'
                  f'<div class="pic" role="img" aria-label="{esc(p["alt"])}"><div class="o">{cover(p)}</div></div></a>')
    peek.append(f'<a class="cd k-{p["key"]}" href="/projects/" tabindex="-1" data-k="{p["key"]}" '
                f'style="{colours(p, True)};--p:{i - middle:g};--n:{i}">{face(p)}</a>')

copy_covers()
body = (ROOT / "scripts" / "projects.template.html").read_text(encoding="utf-8").strip()
body = body.replace("{{HAND}}", "".join(hand)).replace("{{OPEN}}", "\n".join(opened))
page("/projects/", "Things I’ve built · Siddharth Shah",
     "Products Siddharth Shah works on with others, and tools made along the way: MoMoney, WiWo, High Leverage Research, Midwatch, Scout, Monday Move and os.",
     "Projects", body, script("lamp.js") + "\n" + script("deck.js"), og_title="Things I’ve built")

# the homepage is written by hand, apart from the hand of cards between these markers
home = PUBLIC / "index.html"
text = home.read_text(encoding="utf-8")
block = {"css": f'<link rel="stylesheet" href="{asset("cards.css")}">',
         "cards": f'<div class="peek" aria-hidden="true">{"".join(peek)}</div>\n{script("peek.js")}'}
for name, new in block.items():
    text, n = re.subn(rf"(<!-- hand {name} -->).*?(<!-- /hand {name} -->)", lambda m: f"{m[1]}\n{new}\n{m[2]}", text, flags=re.S)
    assert n == 1, f"index.html needs one <!-- hand {name} --> block"
write(home, text)
