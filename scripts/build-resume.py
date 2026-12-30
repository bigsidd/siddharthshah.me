#!/usr/bin/env python3
"""Write public/resume/index.html from the resume repo's resume.md and scripts/resume.template.html.

Usage: python3 scripts/build-resume.py [path/to/resume.md]   (default ../resume/resume.md)

The words come from resume.md, except EARLIER below; the layout comes only from the template. The PDF and Word
files are still made by the resume repo. In the contact line, anything with a digit in it that isn't the
email or LinkedIn address is left off, so a phone number never reaches the page.
"""
import html
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import asset, external, projects, slide

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "public" / "resume" / "index.html"
# One line for each of the first jobs. Only the page has them; the PDF and Word files list title and years.
EARLIER = {
    "Movoto": "Beat revenue targets by 15% managing 400+ real estate agents, and rebuilt how new agents were onboarded.",
    "Holiday Inn": "Led 75 staff and a full P&L at a 197-room, $3.5M hotel. Cut turnover 40% and finished a $1.2M renovation on budget without closing.",
    "Dossier Group": "Ran the fan-vote campaigns that got a client elected an NBA All-Star.",
}
NOTES = re.compile(r"\s*\[(?:CONFIRM|ADD)[^\]]*\]")


def text(s):
    """Escape, curl the quotes and apostrophes, and turn **bold** into <strong>."""
    s = re.sub(r"(\w)'", "\\1\u2019", s)
    s = re.sub(r'"(\S)', "\u201c\\1", s).replace('"', "\u201d")
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", html.escape(s, quote=False))


def bullet(s):
    """A result that opens in bold gets its bold words on their own line."""
    out = text(s)
    m = re.match(r"<strong>(.+?)(,?)</strong>(,?)", out)
    if m and not m.group(1).endswith(":"):
        comma = '<span class="c">,</span>' if m.group(2) or m.group(3) else ""
        out = f'<strong class="lead">{m.group(1)}{comma}</strong> <span class="rest">{out[m.end():].strip()}</span>'
    return f"<li>{out}</li>"


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def split_role(line):
    company, title, dates = [p.strip() for p in line.split(" | ")]
    m = re.fullmatch(r"(.*?)\s*\((.+)\)", dates)
    return {"company": company.strip("*"), "title": title, "dates": m.group(1) if m else dates,
            "acquired": m.group(2) if m else "", "notes": [], "bullets": []}


def parse(source):
    """Return (head, jobs, early, sections). Anything that doesn't fit the expected shape stops the build."""
    lines = [NOTES.sub("", l).strip() for l in source.splitlines()]
    lines = [l for l in lines if l]
    first = next(i for i, l in enumerate(lines) if l.startswith("## "))
    head = lines[:first]
    if len(head) != 5 or not head[0].startswith("# "):
        sys.exit(f"resume.md: expected name, title, contact, headline and summary before the first section, got {len(head)} lines")
    jobs, early, sections, section = [], [], [], None
    for l in lines[first:]:
        if l.startswith("## "):
            section = l[3:]
            if section != "Experience":
                sections.append((section, []))
        elif section != "Experience":
            sections[-1][1].append(l)
        elif l.startswith("**Earlier:**"):
            for item in l[len("**Earlier:**"):].rstrip(".").split(";"):
                m = re.fullmatch(r"(.+?), (.+), (\d{4})\s*–\s*(\d{4})", item.strip())
                if not m:
                    sys.exit(f"resume.md: can't read the earlier job {item.strip()!r}; expected 'Company, Title, 2011–2014'")
                early.append((m[1], m[2], f"{m[3]} – {m[4]}"))
        elif l.startswith("**") and l.count(" | ") == 2:
            jobs.append(split_role(l))
        elif not jobs:
            sys.exit(f"resume.md: text before the first job: {l!r}")
        else:
            jobs[-1]["bullets" if l.startswith("- ") else "notes"].append(l.removeprefix("- "))
    return head, jobs, early, sections


def intro(head):
    name = re.sub(r"\s*\(.+?\)", "", head[0][2:])
    contact = []
    for item in head[2].split(" | "):
        if item == "siddharthshah.me":
            continue
        if re.fullmatch(r"[\w.+-]+@[\w.-]+", item):
            item = f'<a class="u" href="mailto:{item}">{item}</a>'
        elif re.fullmatch(r"linkedin\.com/in/[\w-]+", item):
            item = f'<a class="u" href="https://{item}"><span class="s">LinkedIn</span><span class="c">{item}</span></a>'
        elif re.search(r"\d", item):
            continue
        else:
            item = text(item)
        contact.append(f"<span>{item}</span>")
    return "\n".join([f'<p class="label">{text(head[1])}</p>', f"<h1>{text(name)}</h1>",
                      f'<p class="lede">{text(head[3].strip("*"))}</p>', f"<p>{text(head[4])}</p>",
                      f'<p class="contact">{" ".join(contact)}</p>'])


def job(j, i):
    acquired = f' <span class="acq">{text(j["acquired"])}</span>' if j["acquired"] else ""
    out = [f'<section class="job{"" if i else " first"}" id="{slug(j["company"])}">',
           f'<header><h2>{text(j["company"])}</h2><span class="dates">{text(j["dates"])}</span></header>',
           f'<p class="role">{text(j["title"])}{acquired}</p>']
    out += [f'<p class="note">{text(n)}</p>' for n in j["notes"]]
    if j["bullets"]:
        out += ["<ul>", *map(bullet, j["bullets"]), "</ul>"]
    return "\n".join(out + ["</section>"])


def earlier(jobs):
    """The first jobs sit behind one line that opens: the years they span, then each company, title, dates and one line."""
    def line(company):
        found = [v for k, v in EARLIER.items() if company.startswith(k)]
        if len(found) != 1:
            sys.exit(f"build-resume.py: EARLIER needs one line for {company!r}, which resume.md lists as an earlier job")
        return text(found[0])
    years = [y for _, _, dates in jobs for y in re.findall(r"\d{4}", dates)]
    rows = "\n".join(f'<li><span><strong>{text(company)}</strong>, {text(title)}</span><span class="dates">{dates}</span><p>{line(company)}</p></li>'
                     for company, title, dates in jobs)
    count = f"{len(jobs)} job" + ("" if len(jobs) == 1 else "s")
    return (f'<section class="early" id="earlier">\n<details>\n<summary><h2>Earlier</h2><span class="dates">{min(years)} – {max(years)}</span>'
            f'<span class="n">{count}</span><i aria-hidden="true">+</i></summary>\n<ul>\n{rows}\n</ul>\n</details>\n</section>')


def linked(s):
    """Link each project named in the line to its page here."""
    pages = {p["name"]: p["href"] for p in projects if not external(p)}
    return re.sub(r"\b(" + "|".join(map(re.escape, pages)) + r")\b", lambda m: f'<a class="u" href="{pages[m[1]]}">{m[1]}</a>', s)


def more(title, lines):
    items = []
    for l in lines:
        m = re.fullmatch(r"\*\*(.+?)\*\* \| (.+) \| siddharthshah\.me(/\S+)", l)
        if m:
            items.append(f'<li><a class="u" href="{m[3].rstrip("/")}/">{text(m[1])}</a>: {linked(text(m[2]))}</li>')
        else:
            items += [f"<li>{text(p)}</li>" for p in l.removeprefix("- ").split(" | ")]
    return f'<section class="more" id="{slug(title)}">\n<h2>{text(title)}</h2>\n<ul>\n' + "\n".join(items) + "\n</ul>\n</section>"


def main():
    source = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT.parent / "resume" / "resume.md"
    head, jobs, early, sections = parse(source.read_text(encoding="utf-8"))
    links = [(slug(j["company"]), j["company"]) for j in jobs]
    if early:
        links.append(("earlier", "Earlier"))
    if sections:
        links.append((slug(sections[0][0]), "Projects and skills"))
    fill = {"NAV": "\n".join(f'<a href="#{a}">{text(b)}</a>' for a, b in links), "INTRO": intro(head), "SLIDE": slide(), "TOKENS": asset("tokens.css"), "OGIMAGE": asset("og.png"),
            "BODY": "\n".join([job(j, i) for i, j in enumerate(jobs)] + ([earlier(early)] if early else []) + [more(*s) for s in sections])}
    page = (ROOT / "scripts" / "resume.template.html").read_text(encoding="utf-8")
    OUT.write_text(re.sub(r"\{\{([A-Z]+)\}\}", lambda m: fill[m[1]], page), encoding="utf-8")
    print(f"Wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
