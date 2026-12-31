#!/usr/bin/env python3
"""Write public/projects/<slug>/index.html for every project page in case-studies/, and the sitemap.

    python3 scripts/build-case-studies.py

Each page is a folder, case-studies/<slug>/, holding page.json, body.html and its images. The
slug is the project's key in projects.json. page.json fields:
  lede         one sentence: what it is
  description  one sentence for search and link previews
  updated      YYYY-MM-DD, the page's sitemap lastmod
  facts        two or three [label, value] pairs
  figure       the caption of the first figure in body.html, which fills the coloured top
  store        optional, for an app anyone can get: app (its name), label and apple (its App Store link)

body.html is the page in order: the figure for the coloured top, then the words (class "story")
with at most one more picture. "{{img:name.jpg}}" becomes the image's src, width and
height. The build fails when an image is missing or has no alt text, when the page runs past
MAX_WORDS, or when projects.json doesn't link to it.
"""
import html
import json
import re
import shutil
import struct

from kit import PUBLIC, ROOT, by_key, end_nav, esc, next_card, page, store, top, write

SRC = ROOT / "case-studies"
MAX_WORDS = 220


def jpeg_size(path):
    data = path.read_bytes()
    assert data[:2] == b"\xff\xd8", f"{path.name}: images must be JPEG"
    i = 2
    while i < len(data):
        marker, length = data[i + 1], struct.unpack(">H", data[i + 2:i + 4])[0]
        if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            h, w = struct.unpack(">HH", data[i + 5:i + 9])
            return w, h
        i += 2 + length
    raise AssertionError(f"{path.name}: no size found")


lastmods = {}
for folder in sorted(p for p in SRC.glob("*") if p.is_dir()):
    slug = folder.name
    project = by_key.get(slug)
    url = f"/projects/{slug}/"
    assert project and project["href"] == url, f"{slug}: projects.json needs a project with this key linking to {url}"
    meta = json.loads((folder / "page.json").read_text(encoding="utf-8"))
    for field in ("lede", "description", "updated", "facts", "figure"):
        assert meta.get(field), f"{slug}: page.json needs {field}"
    body = (folder / "body.html").read_text(encoding="utf-8").strip()
    out = PUBLIC / "projects" / slug
    out.mkdir(parents=True, exist_ok=True)

    def image(m):
        src = folder / m[1]
        assert src.is_file(), f"{slug}: {m[1]} is missing"
        shutil.copyfile(src, out / src.name)
        w, h = jpeg_size(src)
        return f'src="{url}{src.name}" width="{w}" height="{h}"'

    body = re.sub(r"\{\{img:([\w.-]+)\}\}", image, body)
    for tag in re.findall(r"<img[^>]*>", body):
        assert re.search(r'alt="[^"]+"', tag) or 'class="av"' in tag, f"{slug}: an image has no alt text: {tag}"
    figure, rest = body.split("<!-- top -->", 1)
    words = len(html.unescape(re.sub(r"<[^>]+>", " ", body)).split())
    assert words <= MAX_WORDS, f"{slug}: {words} words, at most {MAX_WORDS}"
    page(url, f"{project['name']} · Siddharth Shah", meta["description"], "Projects",
         top(slug, project["label"], project["name"], meta["lede"], meta["facts"], figure.strip())
         + f'\n<p class="cap">{esc(meta["figure"])}</p>\n' + rest.strip() + "\n"
         + (store(meta["store"]) + "\n" if meta.get("store") else "") + end_nav(project["name"]) + "\n" + next_card(slug),
         og_title=project["name"])
    lastmods[url] = meta["updated"]

# one sitemap entry per page here; the others are kept as they are
path = PUBLIC / "sitemap.xml"
xml = path.read_text(encoding="utf-8")
for url, day in lastmods.items():
    loc = f"https://siddharthshah.me{url}"
    xml, n = re.subn(rf"(<loc>{re.escape(loc)}</loc>\s*<lastmod>)[^<]*", rf"\g<1>{day}", xml)
    if not n:
        xml = xml.replace("</urlset>", f"  <url>\n    <loc>{loc}</loc>\n    <lastmod>{day}</lastmod>\n  </url>\n</urlset>")
write(path, xml)
