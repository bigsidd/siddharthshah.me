"""Shared pieces for the generated pages: the shell, the cards and the "next project" card."""
import hashlib
import html
import json
import pathlib
import re
import shutil

ROOT = pathlib.Path(__file__).resolve().parent.parent
PUBLIC = ROOT / "public"
SITE = "https://siddharthshah.me"
FIELDS = ("key", "name", "label", "line", "href", "ground", "ink", "alt")
esc = html.escape

projects = json.loads((ROOT / "projects.json").read_text(encoding="utf-8"))
for p in projects:
    for field in FIELDS:
        assert p.get(field), f"{p.get('name')}: projects.json needs {field}"
    assert re.fullmatch(r"#[0-9A-F]{6}", p["ground"]) and re.fullmatch(r"#[0-9A-F]{6}", p["ink"]), f"{p['name']}: colours are #RRGGBB"
by_key = {p["key"]: p for p in projects}


def external(p):
    return p["href"].startswith("http")


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    print(f"Wrote {path.relative_to(ROOT)}")


def asset(name):
    """A /brand/ file with its content hash, so a cached copy never outlives a change."""
    digest = hashlib.sha256((PUBLIC / "brand" / name).read_bytes()).hexdigest()[:10]
    return f"/brand/{name}?v={digest}"


def script(name):
    return "<script>\n" + (ROOT / "scripts" / name).read_text(encoding="utf-8").strip() + "\n</script>"


def slide():
    """The page-to-page slide, for the homepage and the shared shell."""
    return "<style>\n" + (ROOT / "scripts" / "slide.css").read_text(encoding="utf-8").strip() + "\n</style>\n" + script("slide.js")


def cover(p):
    return (ROOT / "covers" / f"{p['key']}.html").read_text(encoding="utf-8").strip()


def copy_covers():
    out = PUBLIC / "projects" / "covers"
    out.mkdir(parents=True, exist_ok=True)
    for src in sorted((ROOT / "covers").glob("*.jpg")):
        shutil.copyfile(src, out / src.name)


def colours(p, name=False):
    return f"--gr:{p['ground']};--on:{p['ink']}" + (f";--vn:c-{p['key']}" if name else "")


def face(p):
    return f'<span class="in"><b>{esc(p["name"])}</b><span class="tag">{esc(p["tag"])}</span><span class="o">{cover(p)}</span></span>'


def go(p):
    """The words and arrow that say where a card leads."""
    text, arrow = ("Visit site", "↗") if external(p) else ("Read more", "→")
    return f'<span class="m"><span>{text}</span><i aria-hidden="true">{arrow}</i></span>'


def next_card(key):
    """The next project with a page here, waiting at the foot of this one."""
    inside = [p for p in projects if not external(p)]
    p = inside[([q["key"] for q in inside].index(key) + 1) % len(inside)]
    return (f'<a class="nx k-{p["key"]}" href="{p["href"]}" style="{colours(p)}"><div><p class="label">Next</p>'
            f'<h2>{esc(p["name"])}</h2><p class="sub">{esc(p["tag"])}</p>{go(p)}</div><span class="cd" aria-hidden="true">{face(p)}</span></a>')


def stores(s):
    """The official App Store and Google Play badges, Apple's first, for an app anyone can get."""
    def badge(store, url, img, size, alt):
        return (f'<a class="{store}" href="{esc(url)}" target="_blank" rel="noopener">'
                f'<img src="{asset(img)}" {size} alt="{esc(alt)}"></a>')
    return (f'<div class="stores"><p>{esc(s["label"])}</p><div>'
            + badge("as", s["apple"], "app-store.svg", 'width="120" height="40"', f'Download {s["app"]} on the App Store')
            + badge("gp", s["google"], "google-play.png", 'width="646" height="250"', f'Get {s["app"]} on Google Play')
            + "</div><small>Apple, the Apple logo and App Store are trademarks of Apple Inc. Google Play and the Google Play logo are trademarks of Google LLC.</small></div>")


def end_nav(name):
    return ('<nav class="end" aria-label="More"><a class="m back" href="/projects/"><i aria-hidden="true">←</i><span>All projects</span></a>'
            f'<a class="m" href="mailto:hello@siddharthshah.me?subject={name.replace(" ", "%20")}"><span>Ask me about {esc(name)}</span></a></nav>')


def top(key, label, title, lede, facts, figure):
    """The coloured top of a project page: the card, grown to full width."""
    p = by_key[key]
    rows = "".join(f"<div><dt>{esc(a)}</dt><dd>{b}</dd></div>" for a, b in facts)
    return (f'<div class="ct k-{key}" style="{colours(p)}"><header class="top split"><div><p class="label">{esc(label)}</p>'
            f'<h1>{esc(title)}</h1><p class="lede">{esc(lede)}</p></div><dl class="facts">{rows}</dl></header>{figure}</div>')


def page(path, title, description, current, body, scripts="", robots="", og_title=None):
    """Write one page inside the shared shell. path is the public URL, e.g. /projects/."""
    def nav(url, label):
        here = ' aria-current="page"' if current == label else ""
        return f'<a class="m" href="{url}"{here}><span>{label}</span></a>'
    shell = (ROOT / "scripts" / "page.template.html").read_text(encoding="utf-8")
    fill = {
        "TITLE": esc(title), "OG_TITLE": esc(og_title or title), "DESCRIPTION": esc(description), "URL": SITE + path,
        "ROBOTS": f'\n<meta name="robots" content="{robots}">' if robots else "",
        "SLIDE": slide(), "OG_IMAGE": asset("og.png"), "TOKENS_CSS": asset("tokens.css"), "CARDS_CSS": asset("cards.css"), "SITE_CSS": asset("site.css"),
        "NAV": nav("/", "Siddharth Shah") + nav("/projects/", "Projects") + nav("/resume/", "Resume"),
        "BODY": body, "SCRIPTS": script("page.js") + scripts,
    }
    out = re.sub(r"\{\{([A-Z_]+)\}\}", lambda m: fill[m.group(1)], shell)
    write(PUBLIC / path.strip("/") / ("" if path.endswith(".html") else "index.html"), out + ("" if out.endswith("\n") else "\n"))
