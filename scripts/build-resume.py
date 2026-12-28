#!/usr/bin/env python3
"""Lay out public/resume/index.html in the site's look, from the resume repo's web page.

    python3 scripts/build-resume.py path/to/resume/out/index.html

The words come from resume.md in the resume repo, whose build.sh writes the page this reads
along with the PDF and Word files. Nothing is reworded here: the career goes on top as a short
list, then every role's results get a line each. If build.sh is given this checkout's path it
puts its own plain page in public/resume/, so run this straight after it.
"""
import pathlib
import re
import sys

from kit import page

if len(sys.argv) != 2:
    sys.exit(__doc__)
raw = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8")
found = re.search(r'<main class="wrap">(.*?)</main>', raw, re.S)
assert found, "that isn't the resume repo's web page"
head, *sections = re.split(r"<h2>", found[1])
LINK = '<a class="txt" '


def grab(pattern, text, default=""):
    m = re.search(pattern, text, re.S)
    return m[1] if m else default


def cap(text):
    return text[:1].upper() + text[1:]


def result(text):
    """A bullet: the bold result on the left, what was done on the right."""
    m = re.match(r"\s*<strong>(.*?)</strong>(.*)", text, re.S)
    if not m:
        return f'<li class="w">{text.strip()}</li>'
    return f'<li><b>{m[1].rstrip(":")}</b><span>{cap(m[2].lstrip(" ,:"))}</span></li>'


def items(text):
    return re.findall(r"<li>(.*?)</li>", text, re.S)


def block(anchor, title, inner, dates="", role="", note=""):
    return (f'<section class="bk" id="{anchor}"><header><h2>{title}</h2>' + (f'<span class="d">{dates}</span>' if dates else "")
            + (f'<p class="r">{role}</p>' if role else "") + "</header>" + (f'<p class="n">{note}</p>' if note else "") + f"<ul>{inner}</ul></section>")


career, blocks = [], []
for section in sections:
    title, rest = section.split("</h2>", 1)
    rest = rest.replace("https://siddharthshah.me/", "/").replace('href="/os"', 'href="/os/"').replace("<a ", LINK)
    if title != "Experience":
        rest = re.sub(r'<h3[^>]*>.*?<strong>(.*?)</strong> <span class="title-r">(.*?)</span></span><span class="dates"><a [^>]*href="([^"]*)">.*?</h3>',
                      rf"<li><b>{LINK}" + r'href="\3">\1</a></b><span>\2</span></li>', rest, flags=re.S)
        if "<ul>" in rest:
            inner = "".join(result(x) for x in items(rest))
        elif "<li>" in rest:
            inner = rest
        else:
            inner = "".join(f'<li class="w">{x}</li>' for x in re.sub("<[^>]+>", "", rest).strip().split(" · "))
        blocks.append(block(f"r{len(blocks)}", title, inner))
        continue
    for part in re.split(r"(?=<h3)", rest):
        if "<h3" not in part:
            continue
        company, role = grab(r"<strong>(.*?)</strong>", part), grab(r'"title-r">(.*?)</span>', part)
        dates, bought = grab(r'"dates">(.*?)</span>', part), grab(r'"acq">(.*?)</span>', part)
        notes = re.findall(r'<p class="note">(.*?)</p>', part, re.S)
        earlier = [n for n in notes if "Earlier" in n]
        anchor = f"r{len(blocks)}"
        years = re.sub(r"[A-Z][a-z]{2} ", "", dates)
        career.append(f'<li><a href="#{anchor}"><b>{company}</b><span>{role}</span><span>{years}</span></a></li>')
        shown = role + (f' <span class="acq">· {cap(bought)}</span>' if bought else "")
        blocks.append(block(anchor, company, "".join(result(x) for x in items(part)), dates, shown, " ".join(n for n in notes if n not in earlier)))
        for job in (re.sub(r"<strong>.*?</strong>\s*", "", earlier[0]).rstrip(".").split("; ") if earlier else []):
            place, *what, when = job.split(", ")
            career.append(f'<li><div class="x"><b>{place}</b><span>{", ".join(what)}</span><span>{when.replace("–", " – ")}</span></div></li>')

files = "".join(f'<a class="m" href="/resume/Siddharth-Shah-Resume.{ext}"><span>{label}</span><i aria-hidden="true">↓</i></a>'
                for ext, label in (("pdf", "PDF"), ("docx", "Word")))
line = lambda name: grab(rf'<p class="{name}">(.*?)</p>', head)
contact = line("contact").replace("<a ", LINK)
body = (f'<header class="top"><p class="label">{line("title")}</p><h1>Siddharth Shah</h1><p class="lede">{line("headline")}</p>'
        f'<p class="proof">{line("proof")}</p><p class="contact">{contact}</p><div class="dl">{files}</div></header>\n<ol class="gl">\n' + "\n".join(career) + "\n</ol>\n" + "\n".join(blocks))
page("/resume/", "Siddharth Shah – Resume", "Resume of Siddharth Shah: customer and partner success leader and former product manager.",
     "Resume", body, robots="noindex,nofollow")
